"""
GIS Service - Grid creation and population analysis

This module handles spatial grid generation and population allocation
across grid cells using actual geometries.
"""

import math
import geopandas as gpd
import pandas as pd
from shapely.geometry import box
import time

from utils.crs import get_projected_crs, reproject_to_wgs84, reproject_to_projected
from utils.logging import get_logger
from utils.errors import AnalysisError

logger = get_logger(__name__)


def create_grid(boundary, grid_size_m):
    """
    Create a regular grid covering the study area.
    
    Generates square grid cells of specified size that cover the study area
    boundary, using appropriate projected CRS for accurate area calculations.
    
    Args:
        boundary: GeoDataFrame with study area boundary (EPSG:4326)
        grid_size_m: Grid cell size in metres
        
    Returns:
        GeoDataFrame: Grid cells with unique IDs (EPSG:4326)
        
    Raises:
        AnalysisError: If grid creation fails
    """
    try:
        logger.info(f"Creating grid with cell size {grid_size_m}m...")
        start_time = time.time()
        
        if boundary is None or boundary.empty:
            raise AnalysisError("Study area boundary is empty")
        
        if grid_size_m <= 0:
            raise AnalysisError(f"Grid size must be positive (got {grid_size_m}m)")
        
        # Get projected CRS for accurate area calculations
        crs = get_projected_crs(boundary)
        logger.info(f"Using projected CRS: {crs}")
        
        # Project boundary
        area = boundary.to_crs(crs)
        minx, miny, maxx, maxy = area.total_bounds
        
        # Create grid cells
        cells = [
            box(x, y, x + grid_size_m, y + grid_size_m)
            for x in _range(minx, maxx, grid_size_m)
            for y in _range(miny, maxy, grid_size_m)
        ]
        
        logger.info(f"Generated {len(cells)} grid cells")
        
        # Create GeoDataFrame
        grid = gpd.GeoDataFrame(geometry=cells, crs=crs)
        
        # Clip to study area using intersection
        logger.info("Clipping grid to study area boundary...")
        grid = gpd.clip(grid, area)
        
        # Add unique grid IDs
        grid["grid_id"] = [f"GRID_{i:04d}" for i in range(1, len(grid) + 1)]
        
        # Convert back to WGS84
        grid = reproject_to_wgs84(grid)
        
        elapsed = time.time() - start_time
        logger.info(f"Grid creation completed: {len(grid)} cells in {elapsed:.2f}s")
        
        return grid
        
    except AnalysisError:
        raise
    except Exception as e:
        logger.error(f"Grid creation failed: {str(e)}")
        raise AnalysisError(f"Could not create analysis grid: {str(e)}")


def _range(start, stop, step):
    """Generate range of values with proper handling of floating point."""
    return [start + i * step for i in range(max(0, math.ceil((stop - start) / step)))]


def attach_population(grid, population, population_column):
    """
    Allocate population data to grid cells.
    
    Handles both point-based and polygon-based population data.
    For points, aggregates within each grid cell.
    For polygons, uses area-weighted allocation.
    
    Args:
        grid: GeoDataFrame of analysis grid (EPSG:4326)
        population: GeoDataFrame of population data (any CRS)
        population_column: Column name with population values
        
    Returns:
        GeoDataFrame: Grid with population column
        
    Raises:
        AnalysisError: If attachment fails
    """
    try:
        logger.info("Attaching population data to grid...")
        start_time = time.time()
        
        if population is None or population.empty:
            logger.warning("Population dataset is empty")
            grid["population"] = 0.0
            return grid
        
        if population_column not in population.columns:
            raise AnalysisError(f"Population column '{population_column}' not found")
        
        # Get projected CRS for accurate area calculations
        crs = get_projected_crs(grid)
        g = grid.to_crs(crs)
        p = population.to_crs(crs)
        
        # Handle point-based population
        if p.geom_type.isin(["Point", "MultiPoint"]).all():
            logger.info("Handling point-based population data...")
            
            points = gpd.sjoin(
                p[[population_column, "geometry"]],
                g[["grid_id", "geometry"]],
                predicate="within",
                how="inner"
            )
            
            values = points.groupby("grid_id")[population_column].sum()
            g["population"] = g.grid_id.map(values).fillna(0)
            
        else:
            # Handle polygon-based population with area-weighted allocation
            logger.info("Handling polygon-based population data...")
            
            # Perform intersection to get overlapping areas
            joined = gpd.overlay(
                g[["grid_id", "geometry"]],
                p[[population_column, "geometry"]],
                how="intersection"
            )
            
            if joined.empty:
                logger.warning("No population-grid intersections found")
                g["population"] = 0.0
            else:
                # Calculate source area before joining
                p_copy = p.copy()
                p_copy["source_area"] = p_copy.geometry.area
                
                # Overlay again with source area
                joined = gpd.overlay(
                    g[["grid_id", "geometry"]],
                    p_copy[[population_column, "source_area", "geometry"]],
                    how="intersection"
                )
                
                # Allocate population proportionally by area
                joined["allocated"] = (
                    joined[population_column] *
                    joined.geometry.area /
                    joined["source_area"]
                )
                
                values = joined.groupby("grid_id")["allocated"].sum()
                g["population"] = g.grid_id.map(values).fillna(0)
        
        # Convert back to WGS84
        result = reproject_to_wgs84(g)
        
        elapsed = time.time() - start_time
        total_pop = result["population"].sum()
        logger.info(
            f"Population attached: {len(result)} grid cells, "
            f"total {total_pop:.0f} in {elapsed:.2f}s"
        )
        
        return result
        
    except AnalysisError:
        raise
    except Exception as e:
        logger.error(f"Population attachment failed: {str(e)}")
        raise AnalysisError(f"Could not attach population data: {str(e)}")
