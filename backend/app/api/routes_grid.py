"""
Spatial Grid Generation API Endpoints
"""

import json
import time
from fastapi import APIRouter, HTTPException
from app.schemas.grid import GridCreateRequest, GridSummaryResponse
from app.services.grid_service import generate_spatial_grid
from app.services.state_manager import state
from app.utils.errors import AnalysisError
from app.utils.logging import get_logger

logger = get_logger(__name__)
router = APIRouter(prefix="/api/grid", tags=["Grid Generation"])

@router.post("/create", response_model=GridSummaryResponse)
def create_grid(payload: GridCreateRequest):
    """
    Generate uniform metric spatial grid cells clipped to study area boundary.
    """
    if state.boundary_gdf is None or state.boundary_gdf.empty:
        raise HTTPException(
            status_code=400,
            detail="No study boundary selected. Please select a study area first."
        )
        
    try:
        grid_gdf = generate_spatial_grid(state.boundary_gdf, grid_size_m=payload.grid_size_m)
        state.grid_gdf = grid_gdf
        state.grid_size_m = payload.grid_size_m
        
        geojson = json.loads(grid_gdf.to_json())
        return GridSummaryResponse(
            total_cells=len(grid_gdf),
            grid_size_m=payload.grid_size_m,
            crs="EPSG:4326 (WGS84) via Metric UTM",
            grid_geojson=geojson,
            created_at=time.strftime("%Y-%m-%d %H:%M:%S")
        )
    except AnalysisError as ae:
        raise HTTPException(status_code=ae.status_code, detail=ae.message)
    except Exception as e:
        logger.error(f"Error creating grid: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/current")
def get_current_grid():
    """Retrieve active grid GeoJSON and stats."""
    if state.grid_gdf is None or state.grid_gdf.empty:
        return {"status": "not_created", "total_cells": 0}
        
    geojson = json.loads(state.grid_gdf.to_json())
    return {
        "status": "ready",
        "total_cells": len(state.grid_gdf),
        "grid_size_m": state.grid_size_m,
        "grid_geojson": geojson
    }
