from typing import Optional, Dict, Any, List
from pydantic import BaseModel, Field

class PopulationAttachRequest(BaseModel):
    dataset_id: str
    population_column: str
    lat_column: Optional[str] = None
    lon_column: Optional[str] = None

class PopulationSummaryResponse(BaseModel):
    total_population: float
    mean_density_per_km2: float
    max_grid_population: float
    shadow_population: Optional[float] = None
    shadow_population_percentage: Optional[float] = None
    grids_with_population: int
    grid_geojson: Dict[str, Any]
    attached_at: str
