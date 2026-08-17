from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field

class GeocodeRequest(BaseModel):
    query: str = Field(..., description="Place name query, e.g. 'Trichy, Tamil Nadu, India'")

class BoundaryFromPointRequest(BaseModel):
    latitude: float = Field(..., ge=-90.0, le=90.0, description="Center latitude in degrees")
    longitude: float = Field(..., ge=-180.0, le=180.0, description="Center longitude in degrees")
    radius_km: float = Field(..., gt=0.0, le=50.0, description="Study radius in kilometres")

class StudyAreaResponse(BaseModel):
    label: str
    center: List[float] = Field(..., description="[lat, lon]")
    bbox: List[float] = Field(..., description="[min_lat, min_lon, max_lat, max_lon]")
    area_km2: float
    boundary_geojson: Dict[str, Any]
    source: str = "OpenStreetMap / Nominatim"
    timestamp: str
