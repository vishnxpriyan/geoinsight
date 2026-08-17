"""
Grid Generation Service
Divides the study area into uniform spatial grid cells in a projected metric coordinate system.
"""

import math
import time
from typing import Tuple
import geopandas as gpd
from shapely.geometry import box
from app.utils.crs import get_projected_crs, reproject_to_wgs84
from app.utils.logging import get_logger
from app.utils.errors import AnalysisError

logger = get_logger(__name__)

def generate_spatial_grid(
    boundary: gpd.GeoDataFrame,
    grid_size_m: int = 1000
) -> gpd.GeoDataFrame:
    """
    Generate square grid polygons covering the study area boundary.
    Clipped cleanly to the study polygon with unique sequential IDs (GRID_0001, etc.).
    """
    try:
        if boundary is None or boundary.empty:
            raise AnalysisError("Study area boundary is missing.")
            
        if grid_size_m < 100 or grid_size_m > 10000:
            raise AnalysisError(f"Grid size {grid_size_m}m is outside allowed range [100m, 10000m].")
            
        start_t = time.time()
        logger.info(f"Generating spatial grid of cell size {grid_size_m}m...")
        
        # Project boundary to metric CRS
        proj_crs = get_projected_crs(boundary)
        boundary_proj = boundary.to_crs(proj_crs)
        minx, miny, maxx, maxy = boundary_proj.total_bounds
        
        # Generate cell bounds
        xs = [minx + i * grid_size_m for i in range(math.ceil((maxx - minx) / grid_size_m) + 1)]
        ys = [miny + j * grid_size_m for j in range(math.ceil((maxy - miny) / grid_size_m) + 1)]
        
        boxes = []
        for i in range(len(xs) - 1):
            for j in range(len(ys) - 1):
                boxes.append(box(xs[i], ys[j], xs[i + 1], ys[j + 1]))
                
        raw_grid = gpd.GeoDataFrame(geometry=boxes, crs=proj_crs)
        
        # Clip to exact study boundary polygon
        clipped_grid = gpd.clip(raw_grid, boundary_proj)
        
        if clipped_grid.empty:
            raise AnalysisError("Grid generation resulted in 0 cells intersecting the study boundary.")
            
        # Filter valid polygon / multipolygon geometries
        clipped_grid = clipped_grid[clipped_grid.geometry.notna() & ~clipped_grid.geometry.is_empty].copy()
        
        # Add sequential Grid IDs and basic metadata
        clipped_grid = clipped_grid.reset_index(drop=True)
        clipped_grid["grid_id"] = [f"GRID_{i+1:04d}" for i in range(len(clipped_grid))]
        clipped_grid["cell_size_m"] = grid_size_m
        
        # Precompute centroids in projected CRS for metric accuracy, then reproject
        proj_centroids = clipped_grid.geometry.centroid
        centroid_gdf = gpd.GeoDataFrame(geometry=proj_centroids, crs=proj_crs)
        centroid_wgs84 = reproject_to_wgs84(centroid_gdf)
        
        # Transform grid back to WGS84 EPSG:4326 for Leaflet map rendering
        grid_wgs84 = reproject_to_wgs84(clipped_grid)
        grid_wgs84["centroid_lat"] = centroid_wgs84.geometry.y
        grid_wgs84["centroid_lon"] = centroid_wgs84.geometry.x
        
        duration = time.time() - start_t
        logger.info(f"Created {len(grid_wgs84)} grid cells in {duration:.2f}s.")
        return grid_wgs84
        
    except AnalysisError:
        raise
    except Exception as e:
        logger.error(f"Failed to generate grid: {e}")
        raise AnalysisError(f"Grid generation failed: {str(e)}")
