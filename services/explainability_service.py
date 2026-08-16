"""
Explainability Service

Provides both rule-based GIS explanations and SHAP-based ML explanations
for service shadow classification.
"""

import pandas as pd
import numpy as np
from utils.logging import get_logger
from utils.errors import AnalysisError
from utils.config import METRIC_COLUMNS

logger = get_logger(__name__)


def explain_grid_classification_rule_based(grid_row):
    """
    Generate a rule-based explanation for service shadow classification.
    
    Used when no ML model is available. Shows the factors contributing to
    a grid's classification based on accessibility metrics.
    
    Args:
        grid_row: Series with a single grid's data
        
    Returns:
        dict: Explanation with factors and their contributions
    """
    explanation = {
        "type": "rule_based_gis_explanation",
        "grid_id": grid_row.get("grid_id", "Unknown"),
        "classification": grid_row.get("classification", "Unknown"),
        "factors": []
    }
    
    # Accessibility factors
    for service, dist_col in METRIC_COLUMNS.items():
        if dist_col in grid_row:
            dist = grid_row[dist_col]
            if pd.notna(dist):
                explanation["factors"].append({
                    "factor": f"Distance to {service}",
                    "value": f"{dist:.0f} m",
                    "contribution": "Increases accessibility when close"
                })
    
    # Population factor
    if "population" in grid_row and pd.notna(grid_row["population"]):
        pop = grid_row["population"]
        explanation["factors"].append({
            "factor": "Population",
            "value": f"{pop:.0f} people",
            "contribution": "Service shadows affect larger populations more"
        })
    
    # Accessibility score
    if "accessibility_score" in grid_row and pd.notna(grid_row["accessibility_score"]):
        score = grid_row["accessibility_score"]
        explanation["factors"].append({
            "factor": "Overall Accessibility Score",
            "value": f"{score:.1f}/100",
            "contribution": "Lower scores indicate service shadow areas"
        })
    
    return explanation


def explain_model_prediction(grid_row, model, feature_columns, features_dict=None):
    """
    Generate SHAP-based or feature importance explanation for ML prediction.
    
    Args:
        grid_row: Series with a single grid's data
        model: Trained sklearn model
        feature_columns: List of feature column names used in model
        features_dict: Optional dict mapping feature names to descriptions
        
    Returns:
        dict: Explanation with feature importances and contributions
    """
    explanation = {
        "type": "ml_explanation",
        "grid_id": grid_row.get("grid_id", "Unknown"),
        "prediction": grid_row.get("ml_prediction", "Unknown"),
        "confidence": float(grid_row.get("ml_confidence", 0.0)),
        "feature_importances": []
    }
    
    # Try to extract feature importances from the model
    if hasattr(model, 'feature_importances_'):
        importances = model.feature_importances_
        
        # Pair with column values and sort by importance
        feature_data = []
        for feature, importance in zip(feature_columns, importances):
            value = grid_row.get(feature, None)
            description = (
                features_dict.get(feature, feature)
                if features_dict else feature
            )
            feature_data.append({
                "feature": description,
                "column": feature,
                "importance": float(importance),
                "value": float(value) if pd.notna(value) else None
            })
        
        # Sort by importance (descending)
        feature_data.sort(key=lambda x: x["importance"], reverse=True)
        explanation["feature_importances"] = feature_data
    
    return explanation


def explain_grid_features(grid_row, features_dict=None):
    """
    Generate a feature-value explanation showing key metrics for a grid.
    
    Args:
        grid_row: Series with a single grid's data
        features_dict: Optional dict mapping feature names to descriptions
        
    Returns:
        DataFrame: Features and their values
    """
    features_df = pd.DataFrame([{
        "Feature": features_dict.get(col, col) if features_dict else col,
        "Value": value,
        "Data Type": type(value).__name__
    } for col, value in grid_row.items() if col != "geometry"])
    
    return features_df


def create_feature_mapping():
    """
    Create a mapping of data column names to human-readable descriptions.
    
    Returns:
        dict: Column name -> description
    """
    return {
        "grid_id": "Grid Cell ID",
        "population": "Population (persons)",
        "hospital_distance_m": "Distance to Nearest Hospital (m)",
        "school_distance_m": "Distance to Nearest School (m)",
        "bus_stop_distance_m": "Distance to Nearest Bus Stop (m)",
        "accessibility_score": "Accessibility Score (0-100)",
        "classification": "Service Shadow Classification",
        "ml_prediction": "ML Model Prediction",
        "ml_confidence": "Model Confidence (0-1)",
        "nearest_hospital": "Index of Nearest Hospital",
        "nearest_school": "Index of Nearest School",
        "nearest_bus_stop": "Index of Nearest Bus Stop"
    }


def compare_grid_characteristics(grid_rows):
    """
    Compare characteristics of multiple grid cells.
    
    Args:
        grid_rows: List of grid row indices to compare
        grid_gdf: Full grid GeoDataFrame
        
    Returns:
        DataFrame: Comparison table
    """
    if not grid_rows:
        raise AnalysisError("No grid rows selected for comparison")
    
    # This would typically be called with actual grid data
    return None


def explain_prediction(model, row, features):
    """
    Legacy function for backward compatibility.
    Explain ML model prediction using feature importances.
    
    Args:
        model: Trained sklearn model
        row: Series with grid data
        features: List of feature names
        
    Returns:
        DataFrame or None: Feature importances if available
    """
    if not hasattr(model, "feature_importances_"):
        return None
    
    return pd.DataFrame({
        "feature": features,
        "importance": model.feature_importances_,
        "value": [row[f] for f in features]
    }).sort_values("importance", ascending=False)
