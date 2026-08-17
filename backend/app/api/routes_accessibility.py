"""
Accessibility Analysis API Endpoints
"""

import json
import time
from fastapi import APIRouter, HTTPException
from app.schemas.accessibility import AccessibilityRequest, AccessibilitySummaryResponse
from app.services.accessibility_service import compute_grid_accessibility
from app.services.state_manager import state
from app.utils.errors import AnalysisError
from app.utils.logging import get_logger

logger = get_logger(__name__)
router = APIRouter(prefix="/api/accessibility", tags=["Accessibility Analysis"])

@router.post("/analyze", response_model=AccessibilitySummaryResponse)
def run_accessibility_analysis(payload: AccessibilityRequest):
    """
    Calculate network and geodesic distances to nearest facilities for each grid cell,
    and compute normalized composite accessibility scores (0-100).
    """
    if state.grid_gdf is None or state.grid_gdf.empty:
        raise HTTPException(status_code=400, detail="Grid not generated. Please generate the spatial grid first.")
        
    if not state.osm_layers:
        raise HTTPException(status_code=400, detail="No facility data loaded. Please fetch OpenStreetMap data first.")
        
    try:
        weights_dict = None
        if payload.weights:
            weights_dict = {
                "Hospital": payload.weights.hospital / 100.0,
                "School": payload.weights.school / 100.0,
                "Bus Stop": payload.weights.bus_stop / 100.0
            }
            state.active_weights = weights_dict
            
        updated_grid = compute_grid_accessibility(
            grid=state.grid_gdf,
            facilities=state.osm_layers,
            road_graph=state.road_graph,
            weights_config=weights_dict,
            use_network=payload.use_network_distance
        )
        
        state.grid_gdf = updated_grid
        scores = updated_grid["accessibility_score"].dropna()
        
        mean_s = float(scores.mean()) if len(scores) > 0 else 0.0
        min_s = float(scores.min()) if len(scores) > 0 else 0.0
        max_s = float(scores.max()) if len(scores) > 0 else 0.0
        
        formula = "Accessibility Score = ∑ [ Weight_i × ( 1 - Distance_i / MaxDistance_i ) ] × 100"
        
        geojson = json.loads(updated_grid.to_json())
        
        return AccessibilitySummaryResponse(
            total_grids=len(updated_grid),
            mean_score=round(mean_s, 1),
            min_score=round(min_s, 1),
            max_score=round(max_s, 1),
            formula_used=formula,
            active_weights=state.active_weights,
            network_routing_active=payload.use_network_distance and (state.road_graph is not None),
            grid_geojson=geojson,
            analyzed_at=time.strftime("%Y-%m-%d %H:%M:%S")
        )
        
    except AnalysisError as ae:
        raise HTTPException(status_code=ae.status_code, detail=ae.message)
    except Exception as e:
        logger.error(f"Accessibility analysis failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))
