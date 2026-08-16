"""
Recommendation Service

Generates potentially suitable candidate sites for infrastructure development
based on service shadow analysis and land suitability.
"""

import geopandas as gpd
import numpy as np
import pandas as pd
import time

from utils.crs import get_projected_crs, reproject_to_wgs84
from utils.logging import get_logger
from utils.errors import AnalysisError

logger = get_logger(__name__)


def generate_candidates(grid, land, roads, facilities, min_facility_distance_m=500):
    """
    Generate potentially suitable candidate infrastructure sites.
    
    Identifies locations that:
    1. Are in or near service shadow areas (underserved zones)
    2. Have available land (from user-provided datasets)
    3. Are at safe distance from existing facilities
    4. Have good road accessibility
    
    Args:
        grid: GeoDataFrame with service shadow classification
        land: GeoDataFrame with available land parcels/zones
        roads: NetworkX road graph (optional)
        facilities: dict of GeoDataFrames with existing facilities
        min_facility_distance_m: Minimum distance from existing facilities
        
    Returns:
        GeoDataFrame: Ranked candidate sites with suitability scores
        
    Raises:
        AnalysisError: If candidate generation fails
    """
    try:
        logger.info("Generating candidate infrastructure sites...")
        start_time = time.time()
        
        # Validate prerequisites
        if land is None or land.empty:
            raise AnalysisError(
                "Land suitability analysis requires authoritative or user-provided "
                "land/parcel/zoning geometry"
            )
        
        if "classification" not in grid.columns:
            raise AnalysisError(
                "Service shadow classification required. "
                "Run service shadow analysis first."
            )
        
        # Get service shadow areas
        shadows = grid[grid["classification"] == "Service Shadow"]
        
        if shadows.empty:
            logger.warning("No service shadow areas detected - no candidates needed")
            return gpd.GeoDataFrame(geometry=[], crs=grid.crs)
        
        logger.info(f"Found {len(shadows)} service shadow grid cells")
        
        # Get projected CRS for spatial analysis
        crs = get_projected_crs(grid)
        logger.info(f"Using projected CRS: {crs}")
        
        # Project geometries
        sites = land.to_crs(crs).copy()
        shadow_union = shadows.to_crs(crs).unary_union
        
        # Filter land parcels within influence zone of shadows (5km buffer)
        influence_zone = shadow_union.buffer(5000)
        sites = sites[sites.geometry.intersects(influence_zone)].copy()
        
        if sites.empty:
            logger.warning("No land parcels found in service shadow influence zones")
            return reproject_to_wgs84(sites)
        
        logger.info(f"Found {len(sites)} land parcels near service shadows")
        
        # Calculate distance to nearest shadow
        shadow_points = shadows.to_crs(crs).geometry.centroid
        sites["distance_to_shadow_m"] = sites.geometry.centroid.apply(
            lambda p: shadow_points.distance(p).min()
        )
        
        logger.info("Calculated distances to service shadows")
        
        # Calculate distance to existing facilities
        all_facilities = [
            v for k, v in facilities.items()
            if k in ("Hospital", "School", "Bus Stop")
            and v is not None
            and not v.empty
        ]
        
        if all_facilities:
            logger.info(f"Calculating distances to existing facilities...")
            
            fac_gdf = gpd.GeoDataFrame(
                pd.concat(all_facilities, ignore_index=True),
                crs=all_facilities[0].crs
            ).to_crs(crs)
            
            facility_points = fac_gdf.geometry.representative_point()
            sites["distance_to_existing_facility_m"] = sites.geometry.centroid.apply(
                lambda p: facility_points.distance(p).min()
            )
            
            # Filter: must be minimum distance from existing facilities
            # (to avoid duplication)
            sites = sites[sites["distance_to_existing_facility_m"] >= min_facility_distance_m]
            logger.info(
                f"After distance filter: {len(sites)} sites "
                f"(minimum {min_facility_distance_m}m from existing)"
            )
        else:
            sites["distance_to_existing_facility_m"] = np.nan
            logger.warning("No existing facilities to consider in distance analysis")
        
        if sites.empty:
            logger.warning("No suitable candidate sites after filtering")
            return reproject_to_wgs84(sites)
        
        # Calculate suitability score
        logger.info("Calculating suitability scores...")
        
        # Component 1: Proximity to shadow areas (closer = better)
        # Normalize 0-1 where 1 = closest to shadow
        max_shadow_dist = sites["distance_to_shadow_m"].max()
        if max_shadow_dist > 0:
            shadow_component = 1 - (sites["distance_to_shadow_m"] / max_shadow_dist)
        else:
            shadow_component = np.ones(len(sites))
        
        # Component 2: Distance from existing facilities (farther = better)
        # Prevents clustering
        if "distance_to_existing_facility_m" in sites.columns:
            existing_dists = sites["distance_to_existing_facility_m"].dropna()
            if len(existing_dists) > 0:
                max_existing_dist = existing_dists.max()
                if max_existing_dist > 0:
                    facility_component = sites["distance_to_existing_facility_m"] / max_existing_dist
                    facility_component = facility_component.fillna(0.5)  # For NaN
                else:
                    facility_component = np.ones(len(sites)) * 0.5
            else:
                facility_component = np.ones(len(sites)) * 0.5
        else:
            facility_component = np.ones(len(sites)) * 0.5
        
        # Component 3: Parcel area (larger = better for development)
        parcel_areas = sites.geometry.area
        max_area = parcel_areas.max()
        if max_area > 0:
            area_component = parcel_areas / max_area
        else:
            area_component = np.ones(len(sites)) * 0.5
        
        # Weighted combination
        # Shadow proximity: 50%, distance from existing: 30%, parcel size: 20%
        sites["suitability_score"] = (
            (shadow_component * 0.5 +
             facility_component * 0.3 +
             area_component * 0.2) * 100
        )
        
        # Assign site IDs
        sites["site_id"] = [f"SITE_{i:04d}" for i in range(1, len(sites) + 1)]
        
        # Sort by suitability score
        sites = sites.sort_values("suitability_score", ascending=False)
        
        # Convert back to WGS84
        result = reproject_to_wgs84(sites)
        
        elapsed = time.time() - start_time
        logger.info(
            f"Candidate generation completed: {len(result)} sites ranked "
            f"in {elapsed:.2f}s"
        )
        
        return result
        
    except AnalysisError:
        raise
    except Exception as e:
        logger.error(f"Candidate site generation failed: {str(e)}")
        raise AnalysisError(f"Could not generate candidate sites: {str(e)}")
