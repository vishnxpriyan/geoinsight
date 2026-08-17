"""
Service Shadow Detection API Endpoints
"""

import json
import time
from fastapi import APIRouter, HTTPException
from app.schemas.shadow import ShadowAnalysisRequest, ShadowSummaryResponse, ShadowDistributionItem
from app.services.shadow_service import detect_service_shadows
from app.services.state_manager import state
from app.utils.errors import AnalysisError
from app.utils.logging import get_logger

logger = get_logger(__name__)
router = APIRouter(prefix="/api/service-shadow", tags=["Service Shadows"])

@router.post("/analyze", response_model=ShadowSummaryResponse)
def analyze_service_shadows(payload: ShadowAnalysisRequest):
    """
    Classify grid cells into Good, Moderate, and Service Shadow categories with deterministic explainable reasons.
    """
    if state.grid_gdf is None or state.grid_gdf.empty:
        raise HTTPException(status_code=400, detail="Grid not generated. Please generate the spatial grid first.")
        
    try:
        thresh_dict = None
        pop_thresh = None
        if payload.thresholds:
            thresh_dict = {
                "hospital_threshold_m": payload.thresholds.hospital_threshold_m,
                "school_threshold_m": payload.thresholds.school_threshold_m,
                "bus_threshold_m": payload.thresholds.bus_threshold_m
            }
            state.active_thresholds = thresh_dict
            pop_thresh = payload.thresholds.population_threshold
            
        updated_grid = detect_service_shadows(
            grid=state.grid_gdf,
            service_focus=payload.service_focus,
            thresholds=thresh_dict,
            population_threshold=pop_thresh
        )
        
        state.grid_gdf = updated_grid
        
        counts = updated_grid["classification"].value_counts().to_dict()
        good_c = counts.get("Good", 0)
        mod_c = counts.get("Moderate", 0)
        sh_c = counts.get("Service Shadow", 0)
        total = len(updated_grid)
        
        has_pop = "population" in updated_grid.columns
        
        distribution = [
            ShadowDistributionItem(
                classification="Good",
                count=good_c,
                percentage=round((good_c / total) * 100.0, 1),
                affected_population=float(updated_grid[updated_grid["classification"] == "Good"]["population"].sum()) if has_pop else None
            ),
            ShadowDistributionItem(
                classification="Moderate",
                count=mod_c,
                percentage=round((mod_c / total) * 100.0, 1),
                affected_population=float(updated_grid[updated_grid["classification"] == "Moderate"]["population"].sum()) if has_pop else None
            ),
            ShadowDistributionItem(
                classification="Service Shadow",
                count=sh_c,
                percentage=round((sh_c / total) * 100.0, 1),
                affected_population=float(updated_grid[updated_grid["classification"] == "Service Shadow"]["population"].sum()) if has_pop else None
            )
        ]
        
        geojson = json.loads(updated_grid.to_json())
        
        return ShadowSummaryResponse(
            total_grids=total,
            good_count=good_c,
            moderate_count=mod_c,
            shadow_count=sh_c,
            distribution=distribution,
            thresholds_applied=state.active_thresholds,
            grid_geojson=geojson,
            analyzed_at=time.strftime("%Y-%m-%d %H:%M:%S")
        )
        
    except AnalysisError as ae:
        raise HTTPException(status_code=ae.status_code, detail=ae.message)
    except Exception as e:
        logger.error(f"Service shadow analysis failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))
