"""
CRS Management Utilities
Handles coordinate reference system transformations for GeoInsight AI
"""

import geopandas as gpd
from shapely.geometry import Point, box
import warnings

from utils.config import WGS84_CRS, UTM_CRS_FALLBACK


def get_projected_crs(geodataframe):
    """
    Get an appropriate projected CRS for a geographic area.
    
    Prefers UTM if available, falls back to Web Mercator (3857).
    
    Args:
        geodataframe: GeoDataFrame with WGS84 geometry
        
    Returns:
        str: EPSG code for projected CRS (e.g., 'EPSG:32643')
    """
    try:
        if hasattr(geodataframe, 'estimate_utm_crs'):
            crs = geodataframe.estimate_utm_crs()
            if crs is not None:
                return crs.to_string()
        return UTM_CRS_FALLBACK
    except Exception:
        return UTM_CRS_FALLBACK


def project_geometry(geometry, target_crs, source_crs=WGS84_CRS):
    """
    Project geometry from source CRS to target CRS.
    
    Args:
        geometry: Shapely geometry
        target_crs: Target EPSG code (e.g., 'EPSG:3857')
        source_crs: Source EPSG code (default: WGS84)
        
    Returns:
        Shapely geometry in target CRS
    """
    from shapely.ops import transform
    import pyproj
    
    if source_crs == target_crs:
        return geometry
    
    try:
        transformer = pyproj.Transformer.from_crs(source_crs, target_crs, always_xy=True)
        return transform(transformer.transform, geometry)
    except Exception as e:
        warnings.warn(f"CRS transformation failed: {e}")
        return geometry


def calculate_distance_meters(point1_wgs84, point2_wgs84, use_network=False):
    """
    Calculate distance between two WGS84 points.
    
    For network distance, use network_service instead.
    For geodesic distance, this uses projected CRS.
    
    Args:
        point1_wgs84: (lat, lon) tuple in WGS84
        point2_wgs84: (lat, lon) tuple in WGS84
        use_network: If True, returns None (use network_service instead)
        
    Returns:
        float: Distance in meters
    """
    if use_network:
        return None  # Use network_service.calculate_network_distance instead
    
    import pyproj
    from shapely.geometry import Point
    
    geod = pyproj.Geod(ellps="WGS84")
    lat1, lon1 = point1_wgs84
    lat2, lon2 = point2_wgs84
    
    _, _, distance = geod.inv(lon1, lat1, lon2, lat2)
    return distance


def reproject_to_projected(geodataframe):
    """
    Reproject a GeoDataFrame from WGS84 to projected CRS.
    
    Args:
        geodataframe: GeoDataFrame (assumed WGS84)
        
    Returns:
        GeoDataFrame: Reprojected to appropriate UTM or fallback CRS
    """
    if geodataframe.crs is None:
        warnings.warn("CRS is None; assuming WGS84")
        geodataframe.set_crs(WGS84_CRS, inplace=True)
    
    if geodataframe.crs.to_string() != WGS84_CRS:
        geodataframe = geodataframe.to_crs(WGS84_CRS)
    
    target_crs = get_projected_crs(geodataframe)
    return geodataframe.to_crs(target_crs)


def reproject_to_wgs84(geodataframe):
    """
    Reproject a GeoDataFrame to WGS84.
    
    Args:
        geodataframe: GeoDataFrame in any CRS
        
    Returns:
        GeoDataFrame: Reprojected to WGS84
    """
    if geodataframe.crs is None:
        warnings.warn("CRS is None; assuming WGS84")
        return geodataframe
    
    if geodataframe.crs.to_string() == WGS84_CRS:
        return geodataframe
    
    return geodataframe.to_crs(WGS84_CRS)


def validate_crs(geodataframe):
    """
    Validate CRS of a GeoDataFrame.
    
    Args:
        geodataframe: GeoDataFrame to validate
        
    Returns:
        tuple: (is_valid: bool, message: str)
    """
    if geodataframe.crs is None:
        return False, "CRS is missing; set it before analysis (e.g., set_crs('EPSG:4326'))"
    
    if geodataframe.crs.to_string() not in [WGS84_CRS, UTM_CRS_FALLBACK]:
        # Warn if not standard, but don't fail
        warnings.warn(f"Using non-standard CRS: {geodataframe.crs.to_string()}")
    
    return True, "CRS is valid"
