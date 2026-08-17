from typing import Optional, Dict, Any, List
from pydantic import BaseModel, Field

class ScenarioRequest(BaseModel):
    service_type: str = Field(..., description="'Hospital', 'School', or 'Bus Stop'")
    latitude: float = Field(..., ge=-90.0, le=90.0)
    longitude: float = Field(..., ge=-180.0, le=180.0)
    scenario_label: Optional[str] = "Hypothetical Facility Simulation"

class ScenarioResponse(BaseModel):
    scenario_label: str
    service_type: str
    facility_coordinate: List[float]
    baseline_accessibility_mean: float
    simulated_accessibility_mean: float
    accessibility_gain_percentage: float
    baseline_shadow_count: int
    remaining_shadow_count: int
    shadow_reduction_count: int
    shadow_reduction_percentage: float
    population_positively_impacted: Optional[float] = None
    baseline_geojson: Dict[str, Any]
    simulated_geojson: Dict[str, Any]
    simulated_at: str
    disclaimer: str = "Scenario Simulation result only. Does not represent actual construction or statutory commitment."
