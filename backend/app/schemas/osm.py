from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field

class OSMFetchRequest(BaseModel):
    service_types: Optional[List[str]] = Field(
        default=["Hospital", "School", "Bus Stop"],
        description="List of services to retrieve"
    )
    fetch_roads: bool = True
    fetch_supporting: bool = True
    force_refresh: bool = False

class ServiceCountSummary(BaseModel):
    service_type: str
    count: int
    geojson: Optional[Dict[str, Any]] = None

class OSMStatusResponse(BaseModel):
    is_loaded: bool
    retrieved_at: Optional[str] = None
    source: str = "OpenStreetMap"
    counts: Dict[str, int]
    layers: Dict[str, Dict[str, Any]]
    road_network_loaded: bool
    road_nodes_count: int
    road_edges_count: int
