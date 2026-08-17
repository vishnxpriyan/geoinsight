"""
Infrastructure Candidate Location Recommendations API Endpoints
"""

import json
import time
from fastapi import APIRouter, HTTPException
from app.schemas.recommendation import (
    RecommendationRequest, RecommendationResponse, CandidateSiteItem
)
from app.services.recommendation_service import generate_candidate_sites, MANDATORY_DISCLAIMER
from app.services.land_service import filter_usable_land_parcels
from app.services.state_manager import state
from app.utils.errors import AnalysisError
from app.utils.logging import get_logger

logger = get_logger(__name__)
router = APIRouter(prefix="/api/recommendations", tags=["Candidate Recommendations"])

@router.post("/generate", response_model=RecommendationResponse)
def generate_recommendations(payload: RecommendationRequest):
    """
    Generate and rank Potentially Suitable Candidate Sites based on spatial deficiency gaps,
    distance separation from existing facilities, and population coverage.
    """
    if state.grid_gdf is None or state.grid_gdf.empty:
        raise HTTPException(status_code=400, detail="Grid not generated. Run grid creation first.")
        
    if "classification" not in state.grid_gdf.columns:
        raise HTTPException(status_code=400, detail="Service shadow analysis required before recommendations.")
        
    try:
        # Check for user land parcels
        land_parcels = None
        land_ds = [v for k, v in state.uploaded_datasets.items() if v["type"] == "land"]
        if land_ds:
            land_parcels = filter_usable_land_parcels(land_ds[0].get("gdf"))
            
        weights_dict = None
        if payload.weights:
            weights_dict = {
                "shadow_proximity": payload.weights.shadow_proximity,
                "existing_facility_distance": payload.weights.existing_facility_distance,
                "parcel_area_or_coverage": payload.weights.parcel_area_or_coverage
            }
            
        cand_gdf, meta = generate_candidate_sites(
            grid=state.grid_gdf,
            facilities=state.osm_layers,
            target_service=payload.service_target,
            land_parcels=land_parcels,
            min_facility_distance_m=payload.min_facility_distance_m,
            max_candidates=payload.max_candidates,
            weights_dict=weights_dict
        )
        
        state.candidates_gdf = cand_gdf
        state.candidates_metadata = meta
        
        items = []
        for idx, row in cand_gdf.iterrows():
            items.append(CandidateSiteItem(
                candidate_id=str(row.get("candidate_id", f"SITE_{idx+1:03d}")),
                latitude=float(row.get("latitude", 0.0)),
                longitude=float(row.get("longitude", 0.0)),
                suitability_score=float(row.get("suitability_score", 0.0)),
                distance_to_shadow_m=float(row.get("distance_to_shadow_m", 0.0)),
                distance_to_existing_facility_m=float(row["distance_to_existing_facility_m"]) if row.get("distance_to_existing_facility_m") is not None and not pd.isna(row.get("distance_to_existing_facility_m")) else None,
                population_served_estimate=float(row["population_served_estimate"]) if row.get("population_served_estimate") is not None and not pd.isna(row.get("population_served_estimate")) else None,
                shadow_grids_served=int(row.get("shadow_grids_served", 0)),
                spatial_reason=str(row.get("spatial_reason", "Identified deficit zone")),
                disclaimer=MANDATORY_DISCLAIMER
            ))
            
        geojson = json.loads(cand_gdf.to_json()) if not cand_gdf.empty else {"type": "FeatureCollection", "features": []}
        
        return RecommendationResponse(
            target_service=payload.service_target,
            candidate_count=len(items),
            top_candidates=items,
            candidates_geojson=geojson,
            formula_description=meta.get("formula", "Spatial Suitability Composite Index"),
            mandatory_disclaimer=MANDATORY_DISCLAIMER,
            generated_at=time.strftime("%Y-%m-%d %H:%M:%S")
        )
        
    except AnalysisError as ae:
        raise HTTPException(status_code=ae.status_code, detail=ae.message)
    except Exception as e:
        logger.error(f"Failed to generate recommendations: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/current")
def get_current_recommendations():
    """Get active candidate recommendations and GeoJSON."""
    if state.candidates_gdf is None or state.candidates_gdf.empty:
        return {
            "status": "not_generated",
            "candidate_count": 0,
            "mandatory_disclaimer": MANDATORY_DISCLAIMER
        }
    return {
        "status": "ready",
        "candidate_count": len(state.candidates_gdf),
        "metadata": state.candidates_metadata,
        "mandatory_disclaimer": MANDATORY_DISCLAIMER,
        "candidates_geojson": json.loads(state.candidates_gdf.to_json())
    }
