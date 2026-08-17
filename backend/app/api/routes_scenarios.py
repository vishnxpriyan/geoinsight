"""
What-If Scenario Simulation API Endpoints
"""

import json
from fastapi import APIRouter, HTTPException
from app.schemas.scenario import ScenarioRequest, ScenarioResponse
from app.services.scenario_service import run_what_if_simulation
from app.services.state_manager import state
from app.utils.errors import AnalysisError
from app.utils.logging import get_logger

logger = get_logger(__name__)
router = APIRouter(prefix="/api/scenario", tags=["Scenario Simulation"])

@router.post("/simulate", response_model=ScenarioResponse)
def simulate_facility_scenario(payload: ScenarioRequest):
    """
    Simulate the addition of a hypothetical facility and calculate resulting accessibility improvements and shadow reductions.
    """
    if state.grid_gdf is None or state.grid_gdf.empty:
        raise HTTPException(status_code=400, detail="Grid not generated.")
        
    if "classification" not in state.grid_gdf.columns:
        raise HTTPException(status_code=400, detail="Service shadow analysis must be run prior to scenario simulation.")
        
    try:
        res = run_what_if_simulation(
            baseline_grid=state.grid_gdf,
            existing_facilities=state.osm_layers,
            hypothetical_service_type=payload.service_type,
            hypothetical_lat=payload.latitude,
            hypothetical_lon=payload.longitude,
            scenario_label=payload.scenario_label or "Hypothetical Facility Simulation",
            active_weights=state.active_weights
        )
        
        state.latest_scenario = res
        
        base_geojson = json.loads(state.grid_gdf.to_json())
        sim_geojson = json.loads(res["simulated_grid"].to_json())
        
        return ScenarioResponse(
            scenario_label=res["scenario_label"],
            service_type=res["service_type"],
            facility_coordinate=res["facility_coordinate"],
            baseline_accessibility_mean=res["baseline_accessibility_mean"],
            simulated_accessibility_mean=res["simulated_accessibility_mean"],
            accessibility_gain_percentage=res["accessibility_gain_percentage"],
            baseline_shadow_count=res["baseline_shadow_count"],
            remaining_shadow_count=res["remaining_shadow_count"],
            shadow_reduction_count=res["shadow_reduction_count"],
            shadow_reduction_percentage=res["shadow_reduction_percentage"],
            population_positively_impacted=res["population_positively_impacted"],
            baseline_geojson=base_geojson,
            simulated_geojson=sim_geojson,
            simulated_at=res["simulated_at"]
        )
        
    except AnalysisError as ae:
        raise HTTPException(status_code=ae.status_code, detail=ae.message)
    except Exception as e:
        logger.error(f"Scenario simulation error: {e}")
        raise HTTPException(status_code=500, detail=str(e))
