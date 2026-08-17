from typing import Optional, Dict, Any, List
from pydantic import BaseModel, Field

class WeightConfig(BaseModel):
    hospital: float = Field(default=50.0, ge=0.0, le=100.0, description="Weight percentage for hospital access")
    school: float = Field(default=30.0, ge=0.0, le=100.0, description="Weight percentage for school access")
    bus_stop: float = Field(default=20.0, ge=0.0, le=100.0, description="Weight percentage for bus/transit access")

class AccessibilityRequest(BaseModel):
    weights: Optional[WeightConfig] = None
    use_network_distance: bool = Field(
        default=True, 
        description="Whether to use real road-network Dijkstra shortest path or Euclidean geodesic"
    )

class AccessibilitySummaryResponse(BaseModel):
    total_grids: int
    mean_score: float
    min_score: float
    max_score: float
    formula_used: str
    active_weights: Dict[str, float]
    network_routing_active: bool
    grid_geojson: Dict[str, Any]
    analyzed_at: str
