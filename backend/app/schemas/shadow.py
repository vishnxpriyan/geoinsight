from typing import Optional, Dict, Any, List
from pydantic import BaseModel, Field

class ShadowThresholdConfig(BaseModel):
    hospital_threshold_m: float = Field(default=5000.0, ge=100.0, description="Max acceptable distance to hospital in metres")
    school_threshold_m: float = Field(default=3000.0, ge=100.0, description="Max acceptable distance to school in metres")
    bus_threshold_m: float = Field(default=2000.0, ge=100.0, description="Max acceptable distance to transit in metres")
    population_threshold: Optional[float] = Field(default=None, description="Optional minimum population for shadow designation")

class ShadowAnalysisRequest(BaseModel):
    service_focus: str = Field(default="All Services", description="'All Services', 'Hospital', 'School', or 'Bus Stop'")
    thresholds: Optional[ShadowThresholdConfig] = None

class ShadowDistributionItem(BaseModel):
    classification: str
    count: int
    percentage: float
    affected_population: Optional[float] = None

class ShadowSummaryResponse(BaseModel):
    total_grids: int
    good_count: int
    moderate_count: int
    shadow_count: int
    distribution: List[ShadowDistributionItem]
    thresholds_applied: Dict[str, float]
    grid_geojson: Dict[str, Any]
    analyzed_at: str
