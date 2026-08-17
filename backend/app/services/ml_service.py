"""
Machine Learning Service
Trains, evaluates, and applies Scikit-Learn models on user-provided validated training data.
Refuses to train or fabricate data if valid training sets are absent.
"""

from typing import Dict, Any, List, Tuple, Optional
import time
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, precision_recall_fscore_support, confusion_matrix, classification_report
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression

from app.utils.config import ML_MIN_SAMPLES, ML_RANDOM_STATE
from app.utils.logging import get_logger
from app.utils.errors import MLError, DataError

logger = get_logger(__name__)

MODELS_MAP = {
    "Decision Tree": DecisionTreeClassifier,
    "Random Forest": RandomForestClassifier,
    "Logistic Regression": LogisticRegression
}

def train_service_classifier(
    df: pd.DataFrame,
    feature_cols: List[str],
    target_col: str,
    model_type: str = "Random Forest",
    test_size: float = 0.25
) -> Tuple[Any, Dict[str, Any]]:
    """
    Train a machine learning classifier on real training records.
    Strictly enforces minimum sample size, non-empty features, and multi-class target checks.
    """
    try:
        if df is None or df.empty:
            raise DataError("Training dataset is empty.")
            
        missing = [col for col in feature_cols + [target_col] if col not in df.columns]
        if missing:
            raise DataError(f"Missing required columns in dataset: {', '.join(missing)}")
            
        # Clean rows
        clean_df = df[feature_cols + [target_col]].dropna().copy()
        n_samples = len(clean_df)
        
        if n_samples < ML_MIN_SAMPLES:
            raise DataError(
                f"Insufficient training samples: {n_samples} complete records found, "
                f"but minimum {ML_MIN_SAMPLES} required for reliable training."
            )
            
        # Check target classes
        unique_targets = clean_df[target_col].unique()
        if len(unique_targets) < 2:
            raise DataError(f"Target column '{target_col}' must contain at least 2 distinct classes. Found: {unique_targets.tolist()}")
            
        X = clean_df[feature_cols]
        y = clean_df[target_col]
        
        # Verify numeric features
        non_numeric = X.select_dtypes(exclude=[np.number]).columns.tolist()
        if non_numeric:
            raise DataError(f"Features must be numeric for ML processing. Non-numeric columns: {', '.join(non_numeric)}")
            
        x_train, x_test, y_train, y_test = train_test_split(
            X, y,
            test_size=test_size,
            random_state=ML_RANDOM_STATE,
            stratify=y if len(unique_targets) <= len(y) / 5 else None
        )
        
        if model_type not in MODELS_MAP:
            raise MLError(f"Unsupported model type '{model_type}'. Choose from: {list(MODELS_MAP.keys())}")
            
        clf_class = MODELS_MAP[model_type]
        if model_type == "Logistic Regression":
            model = clf_class(max_iter=1000, random_state=ML_RANDOM_STATE)
        else:
            model = clf_class(random_state=ML_RANDOM_STATE)
            
        start_t = time.time()
        model.fit(x_train, y_train)
        
        # Evaluate on test split
        y_pred = model.predict(x_test)
        
        acc = float(accuracy_score(y_test, y_pred))
        prec, rec, f1, _ = precision_recall_fscore_support(y_test, y_pred, average="weighted", zero_division=0)
        cm = confusion_matrix(y_test, y_pred).tolist()
        report_text = classification_report(y_test, y_pred, zero_division=0)
        
        # Feature importances
        feature_importances = []
        if hasattr(model, "feature_importances_"):
            for f, imp in zip(feature_cols, model.feature_importances_):
                feature_importances.append({"feature": f, "importance": round(float(imp), 4)})
            feature_importances.sort(key=lambda x: x["importance"], reverse=True)
            
        metrics = {
            "model_type": model_type,
            "accuracy": round(acc, 4),
            "precision": round(float(prec), 4),
            "recall": round(float(rec), 4),
            "f1_score": round(float(f1), 4),
            "confusion_matrix": cm,
            "classes": [str(c) for c in model.classes_],
            "n_train_samples": len(x_train),
            "n_test_samples": len(x_test),
            "classification_report": report_text,
            "training_timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "training_duration_s": round(time.time() - start_t, 3)
        }
        
        logger.info(f"Trained {model_type} on {n_samples} records: Accuracy={acc:.3f}, F1={f1:.3f}")
        return model, metrics, feature_importances
        
    except (DataError, MLError):
        raise
    except Exception as e:
        logger.error(f"ML training failed: {e}")
        raise MLError(f"Machine learning model training failed: {str(e)}")
