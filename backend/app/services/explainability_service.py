"""
Explainability Service
Provides distinct Rule-Based GIS Explanations and Machine Learning Feature Contribution Explanations.
"""

from typing import Dict, Any, Optional, List
import pandas as pd
import numpy as np

from app.utils.config import METRIC_COLUMNS
from app.utils.logging import get_logger

logger = get_logger(__name__)

def generate_rule_based_explanation(grid_row: pd.Series) -> Dict[str, Any]:
    """
    Produce a deterministic rule-based GIS breakdown of why a specific cell is classified as Shadow/Moderate/Good.
    """
    grid_id = str(grid_row.get("grid_id", "GRID_UNKNOWN"))
    classification = str(grid_row.get("classification", "Unclassified"))
    accessibility_score = float(grid_row.get("accessibility_score", 0.0)) if pd.notna(grid_row.get("accessibility_score")) else None
    
    factors = []
    
    # Distance factors
    for service_name, col in METRIC_COLUMNS.items():
        if col in grid_row and pd.notna(grid_row[col]):
            dist_m = float(grid_row[col])
            dist_km = dist_m / 1000.0
            
            status = "Optimal"
            impact = "Positive contribution to accessibility"
            if dist_km > 5.0:
                status = "Critical Deficit"
                impact = "Major contributor to Service Shadow designation"
            elif dist_km > 2.5:
                status = "Sub-optimal"
                impact = "Moderate accessibility deficit"
                
            factors.append({
                "factor": f"{service_name} Network Distance",
                "value": f"{dist_km:.2f} km ({dist_m:.0f} m)",
                "status": status,
                "impact": impact
            })
            
    # Population factor
    if "population" in grid_row and pd.notna(grid_row["population"]):
        pop = float(grid_row["population"])
        factors.append({
            "factor": "Population Density",
            "value": f"{pop:,.0f} residents",
            "status": "High Priority" if pop > 3000 else "Standard",
            "impact": "Amplifies priority ranking for infrastructure intervention" if pop > 3000 else "Standard baseline"
        })
        
    return {
        "explanation_type": "Rule-Based GIS Spatial Explanation",
        "grid_id": grid_id,
        "classification": classification,
        "accessibility_score": accessibility_score,
        "summary": str(grid_row.get("classification_reason", "Standard GIS threshold evaluation")),
        "factors": factors
    }

def generate_ml_feature_explanation(
    grid_row: pd.Series,
    model: Any,
    feature_columns: List[str]
) -> Dict[str, Any]:
    """
    Produce a model-driven feature contribution explanation using trained model feature importances.
    """
    grid_id = str(grid_row.get("grid_id", "GRID_UNKNOWN"))
    
    if model is None or not hasattr(model, "feature_importances_"):
        return {
            "explanation_type": "Machine Learning Feature Contribution",
            "grid_id": grid_id,
            "status": "ML Model not trained or lacks feature importance capability."
        }
        
    contributions = []
    for f, imp in zip(feature_columns, model.feature_importances_):
        val = grid_row.get(f, np.nan)
        val_str = f"{float(val):.2f}" if pd.notna(val) else "N/A"
        contributions.append({
            "feature": f,
            "value": val_str,
            "importance_weight": round(float(imp), 4),
            "direction": "High influence on model classification" if imp > 0.2 else "Moderate/low influence"
        })
        
    contributions.sort(key=lambda x: x["importance_weight"], reverse=True)
    
    return {
        "explanation_type": "Machine Learning Feature Contribution",
        "grid_id": grid_id,
        "model_type": type(model).__name__,
        "contributions": contributions
    }
