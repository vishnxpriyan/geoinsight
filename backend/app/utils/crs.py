"""
CRS Management Utilities
Handles Coordinate Reference System transformations and metric distance conversions.
"""

import warnings
import geopandas as gpd
import pyproj
from shapely.geometry import Point
from app.utils.config import WGS84_CRS, UTM_CRS_FALLBACK
from app.utils.logging import get_logger

logger = get_logger(__name__)

def get_projected_crs(geodataframe: gpd.GeoDataFrame) -> str:
    """
    Determine an appropriate projected metric CRS for a geographic area.
    Prefers estimated UTM zone, falls back to Web Mercator (EPSG:3857).
    """
    try:
        if geodataframe is not None and not geodataframe.empty:
            if hasattr(geodataframe, 'estimate_utm_crs'):
                estimated = geodataframe.estimate_utm_crs()
                if estimated is not None:
                    return estimated.to_string()
        return UTM_CRS_FALLBACK
    except Exception as e:
        logger.warning(f"Could not estimate UTM CRS: {e}. Using fallback {UTM_CRS_FALLBACK}")
        return UTM_CRS_FALLBACK

def reproject_to_projected(geodataframe: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
    """Reproject a GeoDataFrame from WGS84 (EPSG:4326) to an accurate metric projected CRS."""
    if geodataframe is None or geodataframe.empty:
        return geodataframe
    
    gdf = geodataframe.copy()
    if gdf.crs is None:
        gdf.set_crs(WGS84_CRS, inplace=True)
    elif gdf.crs.to_string() != WGS84_CRS:
        gdf = gdf.to_crs(WGS84_CRS)
    
    target_crs = get_projected_crs(gdf)
    return gdf.to_crs(target_crs)

def reproject_to_wgs84(geodataframe: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
    """Reproject a GeoDataFrame to standard WGS84 (EPSG:4326)."""
    if geodataframe is None or geodataframe.empty:
        return geodataframe
    
    gdf = geodataframe.copy()
    if gdf.crs is None:
        gdf.set_crs(WGS84_CRS, inplace=True)
        return gdf
    
    if gdf.crs.to_string() == WGS84_CRS:
        return gdf
    
    return gdf.to_crs(WGS84_CRS)

def calculate_geodesic_distance_m(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Calculate the ellipsoidal distance in metres between two WGS84 coordinate pairs."""
    geod = pyproj.Geod(ellps="WGS84")
    _, _, distance = geod.inv(lon1, lat1, lon2, lat2)
    return float(distance)
