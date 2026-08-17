"""
State Manager Service
Maintains the in-memory spatial session state (study area, OSM layers, grid cells, metrics, ML models).
Architected cleanly to support future PostGIS table sync.
"""

from typing import Dict, Any, Optional
import json
import geopandas as gpd
import pandas as pd

from app.utils.logging import get_logger

logger = get_logger(__name__)

class AppStateManager:
    def __init__(self):
        self.reset()
        
    def reset(self):
        self.study_area_label: Optional[str] = None
        self.boundary_gdf: Optional[gpd.GeoDataFrame] = None
        self.boundary_metadata: Dict[str, Any] = {}
        
        # OSM Layers
        self.osm_layers: Dict[str, gpd.GeoDataFrame] = {}
        self.osm_metadata: Dict[str, Any] = {}
        self.road_graph = None
        
        # Grid & Analysis
        self.grid_gdf: Optional[gpd.GeoDataFrame] = None
        self.grid_size_m: int = 1000
        
        # Weights & Thresholds
        self.active_weights: Dict[str, float] = {"Hospital": 0.5, "School": 0.3, "Bus Stop": 0.2}
        self.active_thresholds: Dict[str, float] = {
            "hospital_threshold_m": 5000.0,
            "school_threshold_m": 3000.0,
            "bus_threshold_m": 2000.0
        }
        
        # Datasets (Uploaded)
        self.uploaded_datasets: Dict[str, Dict[str, Any]] = {}
        
        # ML Models
        self.trained_models: Dict[str, Dict[str, Any]] = {}
        self.active_model_id: Optional[str] = None
        
        # Candidate Recommendations
        self.candidates_gdf: Optional[gpd.GeoDataFrame] = None
        self.candidates_metadata: Dict[str, Any] = {}
        
        # Scenarios
        self.latest_scenario: Optional[Dict[str, Any]] = None

    def to_summary_dict(self) -> Dict[str, Any]:
        """Return a snapshot of current system readiness and record counts."""
        osm_counts = {
            k: len(v) for k, v in self.osm_layers.items()
            if isinstance(v, (gpd.GeoDataFrame, pd.DataFrame)) and not v.empty
        }
        
        sh_counts = {}
        acc_stats = {}
        if self.grid_gdf is not None and not self.grid_gdf.empty:
            if "classification" in self.grid_gdf.columns:
                sh_counts = self.grid_gdf["classification"].value_counts().to_dict()
            if "accessibility_score" in self.grid_gdf.columns:
                acc_stats = {
                    "mean": float(self.grid_gdf["accessibility_score"].mean()),
                    "min": float(self.grid_gdf["accessibility_score"].min()),
                    "max": float(self.grid_gdf["accessibility_score"].max())
                }
                
        return {
            "study_area": self.study_area_label,
            "has_boundary": self.boundary_gdf is not None and not self.boundary_gdf.empty,
            "boundary_metadata": self.boundary_metadata,
            "osm_loaded": len(self.osm_layers) > 0,
            "osm_counts": osm_counts,
            "road_network_loaded": self.road_graph is not None,
            "grid_cells_count": len(self.grid_gdf) if self.grid_gdf is not None else 0,
            "grid_size_m": self.grid_size_m,
            "accessibility_calculated": (
                self.grid_gdf is not None and "accessibility_score" in self.grid_gdf.columns
            ),
            "accessibility_stats": acc_stats,
            "shadows_detected": bool(sh_counts),
            "shadow_counts": sh_counts,
            "candidates_count": len(self.candidates_gdf) if self.candidates_gdf is not None else 0,
            "ml_models_count": len(self.trained_models),
            "uploaded_datasets": list(self.uploaded_datasets.keys())
        }

# Global singleton state manager
state = AppStateManager()
