"""
Geocoding and Study Area Boundary Service
Resolves administrative boundaries and point-radius bounding buffers.
"""

from typing import Dict, Any, Tuple
import osmnx as ox
import geopandas as gpd
from shapely.geometry import Point
from app.utils.logging import get_logger
from app.utils.errors import LocationError
from app.utils.crs import reproject_to_wgs84, get_projected_crs

logger = get_logger(__name__)

def geocode_place_boundary(query: str) -> Tuple[gpd.GeoDataFrame, Dict[str, Any]]:
    """
    Geocode a place query (e.g., 'Trichy, Tamil Nadu, India') to its administrative boundary polygon.
    """
    try:
        logger.info(f"Resolving boundary for query: '{query}'")
        ox.settings.log_console = False
        
        gdf = ox.geocode_to_gdf(query)
        if gdf is None or gdf.empty:
            raise LocationError(f"No boundary found for query '{query}'. Try adding state or country name.")
        
        boundary = gdf[["geometry"]].to_crs(4326)
        
        # Calculate metric area
        proj_crs = get_projected_crs(boundary)
        area_m2 = float(boundary.to_crs(proj_crs).geometry.area.sum())
        area_km2 = area_m2 / 1_000_000.0
        
        centroid = boundary.geometry.iloc[0].centroid
        bounds = boundary.total_bounds # [minx, miny, maxx, maxy] -> [min_lon, min_lat, max_lon, max_lat]
        
        metadata = {
            "label": query,
            "center": [float(centroid.y), float(centroid.x)],
            "bbox": [float(bounds[1]), float(bounds[0]), float(bounds[3]), float(bounds[2])],
            "area_km2": round(area_km2, 2)
        }
        
        return boundary, metadata
        
    except LocationError:
        raise
    except Exception as e:
        logger.error(f"Geocoding error for '{query}': {e}")
        raise LocationError(f"Could not resolve study boundary for '{query}'. Please verify spelling or specify a broader area.")

def create_boundary_from_point(lat: float, lon: float, radius_km: float) -> Tuple[gpd.GeoDataFrame, Dict[str, Any]]:
    """
    Create a circular buffer study area in EPSG:4326 around given coordinates.
    """
    try:
        if not (-90 <= lat <= 90):
            raise LocationError(f"Latitude {lat} is out of bounds [-90, +90].")
        if not (-180 <= lon <= 180):
            raise LocationError(f"Longitude {lon} is out of bounds [-180, +180].")
        if radius_km <= 0 or radius_km > 50:
            raise LocationError(f"Radius {radius_km} km must be between 0.1 and 50 km.")
            
        point_gdf = gpd.GeoDataFrame(geometry=[Point(lon, lat)], crs="EPSG:4326")
        proj_crs = get_projected_crs(point_gdf)
        
        buffer_projected = point_gdf.to_crs(proj_crs).buffer(radius_km * 1000.0)
        boundary = gpd.GeoDataFrame(geometry=buffer_projected, crs=proj_crs).to_crs("EPSG:4326")
        
        area_m2 = float(buffer_projected.area.iloc[0])
        area_km2 = area_m2 / 1_000_000.0
        bounds = boundary.total_bounds
        
        metadata = {
            "label": f"Coordinates ({lat:.4f}, {lon:.4f}) - {radius_km} km radius",
            "center": [lat, lon],
            "bbox": [float(bounds[1]), float(bounds[0]), float(bounds[3]), float(bounds[2])],
            "area_km2": round(area_km2, 2)
        }
        
        return boundary, metadata
    except LocationError:
        raise
    except Exception as e:
        logger.error(f"Error creating point buffer ({lat}, {lon}): {e}")
        raise LocationError(f"Failed to generate study area: {str(e)}")
