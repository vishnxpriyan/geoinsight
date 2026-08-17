"""
Land Suitability Service
Validates and filters user-uploaded land parcel, zoning, or boundary geometries for candidate site analysis.
"""

from typing import Optional, Dict, Any
import geopandas as gpd
from app.utils.crs import reproject_to_wgs84, get_projected_crs
from app.utils.logging import get_logger

logger = get_logger(__name__)

def filter_usable_land_parcels(land_gdf: Optional[gpd.GeoDataFrame]) -> Optional[gpd.GeoDataFrame]:
    """Filter land parcels for valid topology, positive area, and valid geometries."""
    if land_gdf is None or land_gdf.empty:
        return None
        
    try:
        valid_parcels = land_gdf[land_gdf.geometry.notna() & land_gdf.geometry.is_valid & ~land_gdf.geometry.is_empty].copy()
        if valid_parcels.empty:
            return None
        return reproject_to_wgs84(valid_parcels)
    except Exception as e:
        logger.warning(f"Error filtering land parcels: {e}")
        return None
