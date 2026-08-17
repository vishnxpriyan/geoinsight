from typing import Optional, Dict, Any, List
from pydantic import BaseModel, Field

class RecommendationWeights(BaseModel):
    shadow_proximity: float = Field(default=50.0, ge=0.0, le=100.0)
    existing_facility_distance: float = Field(default=30.0, ge=0.0, le=100.0)
    parcel_area_or_coverage: float = Field(default=20.0, ge=0.0, le=100.0)

class RecommendationRequest(BaseModel):
    service_target: str = Field(default="Hospital", description="Target service: 'Hospital', 'School', 'Bus Stop'")
    min_facility_distance_m: float = Field(default=500.0, ge=50.0, description="Minimum separation from existing facilities")
    max_candidates: int = Field(default=10, ge=1, le=50)
    weights: Optional[RecommendationWeights] = None

class CandidateSiteItem(BaseModel):
    candidate_id: str
    latitude: float
    longitude: float
    suitability_score: float
    distance_to_shadow_m: float
    distance_to_existing_facility_m: Optional[float] = None
    population_served_estimate: Optional[float] = None
    shadow_grids_served: int
    spatial_reason: str
    disclaimer: str = "Potentially Suitable Candidate Site based on spatial suitability analysis. Legal ownership, statutory zoning, and construction permissions must be independently verified."

class RecommendationResponse(BaseModel):
    target_service: str
    candidate_count: int
    top_candidates: List[CandidateSiteItem]
    candidates_geojson: Dict[str, Any]
    formula_description: str
    mandatory_disclaimer: str
    generated_at: str
