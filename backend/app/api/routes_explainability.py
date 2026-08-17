"""
Explainable AI API Endpoints
"""

from fastapi import APIRouter, HTTPException
from app.services.explainability_service import (
    generate_rule_based_explanation, generate_ml_feature_explanation
)
from app.services.state_manager import state

router = APIRouter(prefix="/api/explainability", tags=["Explainable AI"])

@router.get("/grid/{grid_id}")
def explain_grid_cell(grid_id: str):
    """
    Return both Rule-Based GIS explanation and ML Feature Contribution explanation for a specific cell.
    """
    if state.grid_gdf is None or state.grid_gdf.empty:
        raise HTTPException(status_code=400, detail="Grid not generated.")
        
    matching = state.grid_gdf[state.grid_gdf["grid_id"] == grid_id]
    if matching.empty:
        raise HTTPException(status_code=404, detail=f"Grid cell '{grid_id}' not found.")
        
    row = matching.iloc[0]
    
    # Rule-based GIS explanation
    rule_exp = generate_rule_based_explanation(row)
    
    # ML explanation if active model exists
    ml_exp = None
    if state.active_model_id and state.active_model_id in state.trained_models:
        m_info = state.trained_models[state.active_model_id]
        ml_exp = generate_ml_feature_explanation(
            row, m_info["model"], m_info["feature_columns"]
        )
        
    return {
        "grid_id": grid_id,
        "rule_based_gis_explanation": rule_exp,
        "ml_feature_explanation": ml_exp
    }
