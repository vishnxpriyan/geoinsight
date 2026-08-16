"""
Machine Learning Service

Provides ML model training, evaluation, and prediction capabilities.
Only uses labelled training data provided by the user - never generates synthetic data.
"""

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics import (
    accuracy_score, precision_recall_fscore_support,
    confusion_matrix, classification_report
)
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
import time

from utils.logging import get_logger
from utils.errors import AnalysisError, DataError
from utils.config import ML_MIN_SAMPLES, ML_TEST_SIZE, ML_RANDOM_STATE

logger = get_logger(__name__)

# Available ML models
MODELS = {
    "Decision Tree": DecisionTreeClassifier,
    "Random Forest": RandomForestClassifier,
    "Logistic Regression": LogisticRegression
}


def validate_training_data(dataframe, features, target):
    """
    Validate that training data meets minimum requirements.
    
    Args:
        dataframe: Training DataFrame
        features: List of feature column names
        target: Target column name
        
    Returns:
        tuple: (is_valid, messages)
        
    Raises:
        DataError: If validation fails with clear reason
    """
    errors = []
    warnings = []
    
    # Check required columns
    missing_cols = [c for c in features + [target] if c not in dataframe.columns]
    if missing_cols:
        errors.append(f"Missing columns: {', '.join(missing_cols)}")
    
    # Check data rows
    clean_data = dataframe[features + [target]].dropna()
    n_samples = len(clean_data)
    
    if n_samples == 0:
        errors.append("After removing missing values, no complete training records remain")
    elif n_samples < ML_MIN_SAMPLES:
        errors.append(
            f"Insufficient training samples: {n_samples} found, "
            f"but {ML_MIN_SAMPLES} required"
        )
    
    # Check class balance
    if n_samples >= ML_MIN_SAMPLES:
        classes = clean_data[target].nunique()
        if classes < 2:
            errors.append(f"Target must have at least 2 classes (found {classes})")
        
        # Check for severe class imbalance
        class_counts = clean_data[target].value_counts()
        if (class_counts.min() / class_counts.max()) < 0.1:
            warnings.append(
                "Warning: Severe class imbalance detected. "
                "Model performance may be degraded."
            )
    
    # Check for numeric features
    numeric_features = dataframe[features].select_dtypes(include=[np.number]).columns
    non_numeric = [f for f in features if f not in numeric_features]
    if non_numeric:
        warnings.append(f"Non-numeric features found: {', '.join(non_numeric)}")
    
    if errors:
        raise DataError(" ".join(errors))
    
    return True, warnings


def train_model(dataframe, features, target, model_name):
    """
    Train a machine learning model using provided labelled data.
    
    Never generates synthetic data. Uses only actual supplied training data.
    
    Args:
        dataframe: Training DataFrame with features and target
        features: List of feature column names
        target: Target column name
        model_name: Model type ("Decision Tree", "Random Forest", "Logistic Regression")
        
    Returns:
        tuple: (model, metrics_dict)
        
    Raises:
        DataError: If training data is invalid
        AnalysisError: If training fails
    """
    try:
        logger.info(f"Starting ML model training: {model_name}")
        start_time = time.time()
        
        # Validate input data
        valid, warnings = validate_training_data(dataframe, features, target)
        for warning in warnings:
            logger.warning(warning)
        
        # Clean data
        clean = dataframe[features + [target]].dropna()
        logger.info(f"Using {len(clean)} training samples (removed {len(dataframe) - len(clean)} with missing values)")
        
        # Split data
        X = clean[features]
        y = clean[target]
        
        x_train, x_test, y_train, y_test = train_test_split(
            X, y,
            test_size=ML_TEST_SIZE,
            stratify=y,
            random_state=ML_RANDOM_STATE
        )
        
        logger.info(
            f"Train/test split: {len(x_train)} training, {len(x_test)} test samples"
        )
        
        # Train model
        if model_name not in MODELS:
            raise DataError(f"Unknown model: {model_name}")
        
        logger.info(f"Instantiating {model_name}...")
        
        if model_name == "Logistic Regression":
            model = MODELS[model_name](max_iter=1000, random_state=ML_RANDOM_STATE)
        else:
            model = MODELS[model_name](random_state=ML_RANDOM_STATE)
        
        logger.info("Training model...")
        model.fit(x_train, y_train)
        
        # Evaluate
        logger.info("Evaluating model...")
        y_pred = model.predict(x_test)
        
        accuracy = accuracy_score(y_test, y_pred)
        precision, recall, f1, _ = precision_recall_fscore_support(
            y_test, y_pred,
            average="weighted",
            zero_division=0
        )
        
        # Classification report
        classification_report_text = classification_report(
            y_test, y_pred,
            output_dict=False
        )
        
        metrics = {
            "model_type": model_name,
            "accuracy": float(accuracy),
            "precision": float(precision),
            "recall": float(recall),
            "f1_score": float(f1),
            "confusion_matrix": confusion_matrix(y_test, y_pred).tolist(),
            "classification_report": classification_report_text,
            "n_training_samples": len(x_train),
            "n_test_samples": len(x_test),
            "features": features,
            "target": target,
            "classes": sorted(y.unique().tolist()),
            "training_timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
        }
        
        elapsed = time.time() - start_time
        logger.info(
            f"Model training completed in {elapsed:.2f}s: "
            f"Accuracy={accuracy:.3f}, F1={f1:.3f}"
        )
        
        return model, metrics
        
    except DataError:
        raise
    except Exception as e:
        logger.error(f"Model training failed: {str(e)}")
        raise AnalysisError(f"Could not train model: {str(e)}")


def predict_grid_classification(grid, model, features, feature_columns):
    """
    Apply trained model to predict service shadow classification for grids.
    
    Args:
        grid: GeoDataFrame with analysis grid
        model: Trained sklearn model
        features: Feature names used during training
        feature_columns: GeoDataFrame column names (may differ from training feature names)
        
    Returns:
        GeoDataFrame: Grid with predictions and prediction probabilities
        
    Raises:
        AnalysisError: If prediction fails
    """
    try:
        logger.info(f"Applying model prediction to {len(grid)} grid cells...")
        
        if features != feature_columns:
            logger.info("Mapping training feature names to grid column names")
        
        # Prepare feature data
        X_grid = grid[feature_columns].copy()
        
        # Remove rows with missing values for prediction features
        valid_mask = X_grid.notna().all(axis=1)
        valid_count = valid_mask.sum()
        
        if valid_count == 0:
            logger.warning("No grid cells have all required features for prediction")
            grid["ml_prediction"] = None
            grid["ml_confidence"] = 0.0
            return grid
        
        logger.info(f"Predicting for {valid_count} grid cells with complete features")
        
        # Make predictions
        predictions = np.empty(len(grid), dtype=object)
        predictions[:] = None
        confidences = np.zeros(len(grid))
        
        X_valid = X_grid[valid_mask]
        pred = model.predict(X_valid)
        
        if hasattr(model, 'predict_proba'):
            proba = model.predict_proba(X_valid)
            conf = np.max(proba, axis=1)
        else:
            conf = np.ones(len(pred))
        
        predictions[valid_mask] = pred
        confidences[valid_mask] = conf
        
        grid["ml_prediction"] = predictions
        grid["ml_confidence"] = confidences
        
        logger.info("Model prediction completed")
        return grid
        
    except Exception as e:
        logger.error(f"Model prediction failed: {str(e)}")
        raise AnalysisError(f"Could not apply model prediction: {str(e)}")
