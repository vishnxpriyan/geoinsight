"""
Location and Study Area API Endpoints
"""

import json
from fastapi import APIRouter, HTTPException, Query
from app.schemas.location import GeocodeRequest, BoundaryFromPointRequest, StudyAreaResponse
from app.services.geocoding_service import geocode_place_boundary, create_boundary_from_point
from app.services.state_manager import state
from app.utils.errors import LocationError
from app.utils.logging import get_logger
import time

logger = get_logger(__name__)
router = APIRouter(prefix="/api/location", tags=["Location & Study Area"])

@router.post("/search", response_model=StudyAreaResponse)
def search_location(payload: GeocodeRequest):
    """
    Search and resolve real administrative boundary from OpenStreetMap / Nominatim.
    """
    try:
        boundary_gdf, meta = geocode_place_boundary(payload.query)
        state.study_area_label = meta["label"]
        state.boundary_gdf = boundary_gdf
        state.boundary_metadata = meta
        
        geojson = json.loads(boundary_gdf.to_json())
        return StudyAreaResponse(
            label=meta["label"],
            center=meta["center"],
            bbox=meta["bbox"],
            area_km2=meta["area_km2"],
            boundary_geojson=geojson,
            source="OpenStreetMap / Nominatim",
            timestamp=time.strftime("%Y-%m-%d %H:%M:%S")
        )
    except LocationError as le:
        raise HTTPException(status_code=le.status_code, detail=le.message)
    except Exception as e:
        logger.error(f"Unexpected error in /search: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/point-buffer", response_model=StudyAreaResponse)
def create_point_buffer(payload: BoundaryFromPointRequest):
    """
    Create a precise circular study boundary in EPSG:4326 around given coordinates and radius.
    """
    try:
        boundary_gdf, meta = create_boundary_from_point(payload.latitude, payload.longitude, payload.radius_km)
        state.study_area_label = meta["label"]
        state.boundary_gdf = boundary_gdf
        state.boundary_metadata = meta
        
        geojson = json.loads(boundary_gdf.to_json())
        return StudyAreaResponse(
            label=meta["label"],
            center=meta["center"],
            bbox=meta["bbox"],
            area_km2=meta["area_km2"],
            boundary_geojson=geojson,
            source="Coordinate Geodesic Buffer",
            timestamp=time.strftime("%Y-%m-%d %H:%M:%S")
        )
    except LocationError as le:
        raise HTTPException(status_code=le.status_code, detail=le.message)
    except Exception as e:
        logger.error(f"Unexpected error in /point-buffer: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/current")
def get_current_location():
    """Get active study area and boundary GeoJSON if set."""
    if state.boundary_gdf is None or state.boundary_gdf.empty:
        return {"status": "not_set", "message": "No study area selected yet."}
    return {
        "status": "ready",
        "label": state.study_area_label,
        "metadata": state.boundary_metadata,
        "boundary_geojson": json.loads(state.boundary_gdf.to_json())
    }
