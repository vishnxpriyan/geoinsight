from typing import Optional, Dict, Any, List
from pydantic import BaseModel

class ProjectSummaryReport(BaseModel):
    study_area: str
    analysis_date: str
    grid_size_m: int
    total_grid_cells: int
    osm_facilities_count: Dict[str, int]
    service_shadow_counts: Dict[str, int]
    total_population: Optional[float] = None
    population_in_shadow: Optional[float] = None
    mean_accessibility_score: Optional[float] = None
    candidates_count: int
    ml_model_used: Optional[str] = None
    ml_accuracy: Optional[float] = None
    disclaimer: str
