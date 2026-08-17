"""
Candidate Location Recommendation Service
Generates and ranks Potentially Suitable Candidate Sites for public services based on spatial deficiency gaps,
distance separation from existing facilities, and population coverage.
"""

from typing import Dict, Any, Optional, List, Tuple
import time
import numpy as np
import pandas as pd
import geopandas as gpd
from shapely.geometry import Point

from app.utils.crs import get_projected_crs, reproject_to_wgs84, calculate_geodesic_distance_m
from app.utils.logging import get_logger
from app.utils.errors import AnalysisError

logger = get_logger(__name__)

MANDATORY_DISCLAIMER = (
    "Candidate sites represent spatial suitability based on the available datasets. "
    "They do not establish land ownership, legal availability, zoning approval, "
    "environmental clearance, or construction permission."
)

def generate_candidate_sites(
    grid: gpd.GeoDataFrame,
    facilities: Dict[str, gpd.GeoDataFrame],
    target_service: str = "Hospital",
    land_parcels: Optional[gpd.GeoDataFrame] = None,
    min_facility_distance_m: float = 500.0,
    max_candidates: int = 10,
    weights_dict: Optional[Dict[str, float]] = None
) -> Tuple[gpd.GeoDataFrame, Dict[str, Any]]:
    """
    Generate and rank candidate sites:
    1. Focuses on areas within or immediately adjacent to detected Service Shadows
    2. Enforces minimum separation distance from existing facilities to prevent redundancy
    3. Scores sites based on:
       - Proximity to high-density service shadow cells (50%)
       - Distance from existing facilities of same type (30%)
       - Spatial coverage / parcel area (20%)
    """
    try:
        if grid is None or grid.empty:
            raise AnalysisError("Analysis grid is empty.")
            
        if "classification" not in grid.columns:
            raise AnalysisError("Service shadow classification not found. Please run Service Shadow Detection first.")
            
        start_t = time.time()
        logger.info(f"Generating candidate sites for target service: '{target_service}'...")
        
        proj_crs = get_projected_crs(grid)
        grid_proj = grid.to_crs(proj_crs).copy()
        
        # Identify shadow cells
        shadows_proj = grid_proj[grid_proj["classification"] == "Service Shadow"].copy()
        
        if shadows_proj.empty:
            # Check moderates if no pure shadows
            shadows_proj = grid_proj[grid_proj["classification"] == "Moderate"].copy()
            
        if shadows_proj.empty:
            logger.info("No service shadow or moderate deficit zones detected; all areas are well served.")
            empty_gdf = gpd.GeoDataFrame(geometry=[], crs="EPSG:4326")
            return empty_gdf, {"count": 0, "disclaimer": MANDATORY_DISCLAIMER}
            
        # Get existing facilities of target type
        target_fac_gdf = facilities.get(target_service)
        fac_points_proj = None
        if target_fac_gdf is not None and not target_fac_gdf.empty:
            fac_points_proj = target_fac_gdf.to_crs(proj_crs).geometry.representative_point()
            
        # Candidate pool: either user parcels or centroids of shadow cells
        candidates_list = []
        
        if land_parcels is not None and not land_parcels.empty:
            # Use user-supplied parcel geometries intersecting shadow influence zones (3km buffer)
            shadow_union = shadows_proj.unary_union.buffer(3000.0)
            parcels_proj = land_parcels.to_crs(proj_crs)
            nearby_parcels = parcels_proj[parcels_proj.geometry.intersects(shadow_union)].copy()
            
            if not nearby_parcels.empty:
                for idx, parcel in nearby_parcels.iterrows():
                    c_pt = parcel.geometry.centroid
                    candidates_list.append({
                        "geometry": c_pt,
                        "parcel_area_m2": float(parcel.geometry.area),
                        "source": "User Land Parcel"
                    })
                    
        # If no parcels or insufficient, use shadow cluster centroids
        if not candidates_list:
            for idx, cell in shadows_proj.iterrows():
                candidates_list.append({
                    "geometry": cell.geometry.centroid,
                    "parcel_area_m2": float(cell.geometry.area),
                    "source": f"Shadow Cell Centroid ({cell.get('grid_id', 'GRID')})"
                })
                
        if not candidates_list:
            empty_gdf = gpd.GeoDataFrame(geometry=[], crs="EPSG:4326")
            return empty_gdf, {"count": 0, "disclaimer": MANDATORY_DISCLAIMER}
            
        cand_gdf = gpd.GeoDataFrame(candidates_list, crs=proj_crs)
        
        # Calculate separation distance from existing facilities
        if fac_points_proj is not None and len(fac_points_proj) > 0:
            fac_union = fac_points_proj.unary_union
            cand_gdf["distance_to_existing_facility_m"] = cand_gdf.geometry.apply(
                lambda p: float(fac_points_proj.distance(p).min())
            )
            # Enforce minimum separation distance
            cand_gdf = cand_gdf[cand_gdf["distance_to_existing_facility_m"] >= min_facility_distance_m].copy()
        else:
            cand_gdf["distance_to_existing_facility_m"] = np.nan
            
        if cand_gdf.empty:
            logger.info("No candidates satisfied minimum separation distance filter.")
            empty_gdf = gpd.GeoDataFrame(geometry=[], crs="EPSG:4326")
            return empty_gdf, {"count": 0, "disclaimer": MANDATORY_DISCLAIMER}
            
        # Calculate distance to nearest shadow cell centroid
        shadow_centroids = shadows_proj.geometry.centroid
        cand_gdf["distance_to_shadow_m"] = cand_gdf.geometry.apply(
            lambda p: float(shadow_centroids.distance(p).min())
        )
        
        # Calculate population in 2km coverage buffer
        pop_col_present = "population" in grid_proj.columns
        est_pops = []
        shadows_served = []
        
        for idx, cand in cand_gdf.iterrows():
            coverage_buf = cand.geometry.buffer(2000.0) # 2km radius
            inter_shadows = shadows_proj[shadows_proj.geometry.intersects(coverage_buf)]
            shadows_served.append(len(inter_shadows))
            
            if pop_col_present:
                inter_cells = grid_proj[grid_proj.geometry.intersects(coverage_buf)]
                est_pops.append(float(inter_cells["population"].sum()))
            else:
                est_pops.append(np.nan)
                
        cand_gdf["shadow_grids_served"] = shadows_served
        cand_gdf["population_served_estimate"] = est_pops
        
        # Calculate Suitability Score (0 - 100)
        # Component 1: Proximity to shadow (closer = higher)
        max_s_dist = cand_gdf["distance_to_shadow_m"].max()
        comp_shadow = 1.0 - (cand_gdf["distance_to_shadow_m"] / max_s_dist) if max_s_dist > 0 else np.ones(len(cand_gdf))
        
        # Component 2: Distance from existing facility (farther = higher, to fill gap)
        if "distance_to_existing_facility_m" in cand_gdf.columns and cand_gdf["distance_to_existing_facility_m"].notna().any():
            max_f_dist = cand_gdf["distance_to_existing_facility_m"].max()
            comp_fac = (cand_gdf["distance_to_existing_facility_m"] / max_f_dist) if max_f_dist > 0 else np.ones(len(cand_gdf)) * 0.5
        else:
            comp_fac = np.ones(len(cand_gdf)) * 0.5
            
        # Component 3: Shadows served coverage
        max_sh_served = cand_gdf["shadow_grids_served"].max()
        comp_cov = (cand_gdf["shadow_grids_served"] / max_sh_served) if max_sh_served > 0 else np.ones(len(cand_gdf)) * 0.5
        
        # Weights
        w_shadow = 0.50
        w_fac = 0.30
        w_cov = 0.20
        if weights_dict:
            w_shadow = weights_dict.get("shadow_proximity", 50.0) / 100.0
            w_fac = weights_dict.get("existing_facility_distance", 30.0) / 100.0
            w_cov = weights_dict.get("parcel_area_or_coverage", 20.0) / 100.0
            
        suitability = (w_shadow * comp_shadow + w_fac * comp_fac + w_cov * comp_cov) * 100.0
        cand_gdf["suitability_score"] = np.round(suitability, 1)
        
        # Sort descending by suitability score
        cand_gdf = cand_gdf.sort_values(by="suitability_score", ascending=False).head(max_candidates).copy()
        cand_gdf = cand_gdf.reset_index(drop=True)
        cand_gdf["candidate_id"] = [f"SITE_{i+1:03d}" for i in range(len(cand_gdf))]
        
        # Convert to WGS84 for response
        cand_wgs84 = reproject_to_wgs84(cand_gdf)
        cand_wgs84["latitude"] = np.round(cand_wgs84.geometry.y, 6)
        cand_wgs84["longitude"] = np.round(cand_wgs84.geometry.x, 6)
        
        # Add spatial reasoning
        reasons = []
        for idx, row in cand_wgs84.iterrows():
            reason = (
                f"Candidate site resolves service deficit for {row['shadow_grids_served']} shadow grid cells. "
                f"Located {row['distance_to_shadow_m']:.0f}m from nearest deficit center"
            )
            if pd.notna(row.get("distance_to_existing_facility_m")):
                reason += f" and maintains {row['distance_to_existing_facility_m']:.0f}m buffer from existing {target_service.lower()}s."
            else:
                reason += "."
            reasons.append(reason)
            
        cand_wgs84["spatial_reason"] = reasons
        cand_wgs84["disclaimer"] = MANDATORY_DISCLAIMER
        
        meta = {
            "count": len(cand_wgs84),
            "target_service": target_service,
            "formula": f"Suitability = ({w_shadow*100:.0f}% Shadow Proximity) + ({w_fac*100:.0f}% Facility Separation) + ({w_cov*100:.0f}% Deficit Coverage)",
            "disclaimer": MANDATORY_DISCLAIMER,
            "duration_s": round(time.time() - start_t, 2)
        }
        
        return cand_wgs84, meta
        
    except AnalysisError:
        raise
    except Exception as e:
        logger.error(f"Candidate site generation failed: {e}")
        raise AnalysisError(f"Failed to generate candidate sites: {str(e)}")
