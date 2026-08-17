"""
Population Service
Aggregates point-based or polygon-based population records into spatial grid cells.
"""

from typing import Dict, Any, Optional
import time
import pandas as pd
import geopandas as gpd
from shapely.geometry import Point

from app.utils.crs import get_projected_crs, reproject_to_wgs84
from app.utils.logging import get_logger
from app.utils.errors import DataError, AnalysisError

logger = get_logger(__name__)

def attach_population_to_grid(
    grid: gpd.GeoDataFrame,
    population_data: gpd.GeoDataFrame,
    pop_col_name: str
) -> gpd.GeoDataFrame:
    """
    Allocate user-uploaded real population records onto the analysis grid.
    Points are aggregated via spatial join. Polygons use area-weighted intersection.
    """
    try:
        if grid is None or grid.empty:
            raise AnalysisError("Analysis grid is empty.")
            
        if population_data is None or population_data.empty:
            raise DataError("Uploaded population dataset is empty.")
            
        if pop_col_name not in population_data.columns:
            raise DataError(f"Population column '{pop_col_name}' not found in uploaded dataset.")
            
        start_t = time.time()
        logger.info(f"Attaching population column '{pop_col_name}' to grid...")
        
        # Ensure clean numeric values
        pop_df = population_data.copy()
        pop_df[pop_col_name] = pd.to_numeric(pop_df[pop_col_name], errors="coerce").fillna(0)
        
        # Reproject both to metric projected CRS for accurate area operations
        proj_crs = get_projected_crs(grid)
        grid_proj = grid.to_crs(proj_crs).copy()
        pop_proj = pop_df.to_crs(proj_crs).copy()
        
        # Check geometry type
        is_point = pop_proj.geom_type.isin(["Point", "MultiPoint"]).all()
        
        if is_point:
            # Spatial join points into polygons
            joined = gpd.sjoin(
                pop_proj[[pop_col_name, "geometry"]],
                grid_proj[["grid_id", "geometry"]],
                how="inner",
                predicate="within"
            )
            
            pop_sums = joined.groupby("grid_id")[pop_col_name].sum()
            grid_proj["population"] = grid_proj["grid_id"].map(pop_sums).fillna(0.0)
            
        else:
            # Polygon area-weighted interpolation
            pop_proj["source_area"] = pop_proj.geometry.area
            pop_proj = pop_proj[pop_proj["source_area"] > 0].copy()
            
            # Intersection overlay
            overlay = gpd.overlay(
                grid_proj[["grid_id", "geometry"]],
                pop_proj[[pop_col_name, "source_area", "geometry"]],
                how="intersection"
            )
            
            if not overlay.empty:
                overlay["overlap_area"] = overlay.geometry.area
                overlay["allocated_pop"] = (
                    overlay[pop_col_name] * (overlay["overlap_area"] / overlay["source_area"])
                )
                pop_sums = overlay.groupby("grid_id")["allocated_pop"].sum()
                grid_proj["population"] = grid_proj["grid_id"].map(pop_sums).fillna(0.0)
            else:
                grid_proj["population"] = 0.0
                
        # Calculate population density (people / km²)
        grid_area_km2 = (grid_proj.geometry.area) / 1_000_000.0
        grid_proj["population_density_per_km2"] = np.round(grid_proj["population"] / np.maximum(grid_area_km2, 0.001), 1)
        grid_proj["population"] = np.round(grid_proj["population"], 0)
        
        # Convert back to WGS84
        result = reproject_to_wgs84(grid_proj)
        
        duration = time.time() - start_t
        total_p = result["population"].sum()
        logger.info(f"Attached population to {len(result)} cells. Total population: {total_p:,.0f} in {duration:.2f}s.")
        return result
        
    except (DataError, AnalysisError):
        raise
    except Exception as e:
        logger.error(f"Failed to attach population data: {e}")
        raise AnalysisError(f"Population attachment failed: {str(e)}")
