"""
Land Suitability API Endpoints
"""

import json
from fastapi import APIRouter, HTTPException
from app.services.state_manager import state
from app.services.land_service import filter_usable_land_parcels

router = APIRouter(prefix="/api/land", tags=["Land Suitability"])

@router.get("/status")
def get_land_status():
    """Check if authoritative or user-supplied land parcels/zoning geometries are loaded."""
    land_datasets = [v for k, v in state.uploaded_datasets.items() if v["type"] == "land"]
    
    if not land_datasets:
        return {
            "status": "not_provided",
            "message": "No authoritative land parcel or zoning dataset provided by user.",
            "parcels_count": 0,
            "disclaimer": "The system will recommend candidate sites based on spatial deficit analysis without claiming legal ownership."
        }
        
    ds = land_datasets[0]
    gdf = ds.get("gdf")
    usable = filter_usable_land_parcels(gdf)
    count = len(usable) if usable is not None else 0
    
    return {
        "status": "loaded",
        "dataset_name": ds["name"],
        "parcels_count": count,
        "is_spatial": ds["is_spatial"],
        "geojson": json.loads(usable.to_json()) if usable is not None else None,
        "disclaimer": "Candidate parcels indicate spatial geometric compatibility only."
    }
