from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field

class GridCreateRequest(BaseModel):
    grid_size_m: int = Field(
        default=1000, 
        ge=200, 
        le=10000, 
        description="Grid cell size in metres (e.g. 500, 1000, 2000)"
    )

class GridSummaryResponse(BaseModel):
    total_cells: int
    grid_size_m: int
    crs: str
    grid_geojson: Dict[str, Any]
    created_at: str
