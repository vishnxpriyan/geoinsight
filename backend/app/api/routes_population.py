"""
Population Spatial Aggregation API Endpoints
"""

import json
import time
from fastapi import APIRouter, HTTPException
from app.schemas.population import PopulationAttachRequest, PopulationSummaryResponse
from app.services.population_service import attach_population_to_grid
from app.services.state_manager import state
from app.utils.errors import DataError, AnalysisError
from app.utils.logging import get_logger

logger = get_logger(__name__)
router = APIRouter(prefix="/api/population", tags=["Population Analysis"])

@router.post("/attach", response_model=PopulationSummaryResponse)
def attach_population(payload: PopulationAttachRequest):
    """
    Allocate user-uploaded real population data onto the spatial grid cells.
    """
    if state.grid_gdf is None or state.grid_gdf.empty:
        raise HTTPException(status_code=400, detail="Grid not generated. Please generate the spatial grid first.")
        
    if payload.dataset_id not in state.uploaded_datasets:
        raise HTTPException(status_code=404, detail=f"Dataset '{payload.dataset_id}' not found.")
        
    ds = state.uploaded_datasets[payload.dataset_id]
    pop_target = ds["gdf"] if ds["gdf"] is not None else ds["df"]
    
    try:
        updated_grid = attach_population_to_grid(
            grid=state.grid_gdf,
            population_data=pop_target,
            pop_col_name=payload.population_column
        )
        
        state.grid_gdf = updated_grid
        
        tot_pop = float(updated_grid["population"].sum())
        mean_dens = float(updated_grid["population_density_per_km2"].mean())
        max_pop = float(updated_grid["population"].max())
        pop_grids = int((updated_grid["population"] > 0).sum())
        
        sh_pop = None
        sh_pct = None
        if "classification" in updated_grid.columns:
            sh_mask = updated_grid["classification"] == "Service Shadow"
            sh_pop = float(updated_grid.loc[sh_mask, "population"].sum())
            sh_pct = round((sh_pop / max(tot_pop, 1.0)) * 100.0, 1)
            
        geojson = json.loads(updated_grid.to_json())
        
        return PopulationSummaryResponse(
            total_population=round(tot_pop, 0),
            mean_density_per_km2=round(mean_dens, 1),
            max_grid_population=round(max_pop, 0),
            shadow_population=round(sh_pop, 0) if sh_pop is not None else None,
            shadow_population_percentage=sh_pct,
            grids_with_population=pop_grids,
            grid_geojson=geojson,
            attached_at=time.strftime("%Y-%m-%d %H:%M:%S")
        )
        
    except (DataError, AnalysisError) as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
    except Exception as e:
        logger.error(f"Error attaching population: {e}")
        raise HTTPException(status_code=500, detail=str(e))
