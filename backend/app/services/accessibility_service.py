"""
Accessibility Service
Calculates network and geodesic distances to nearest facilities and computes multi-criteria accessibility indices.
"""

from typing import Dict, Any, Optional
import time
import numpy as np
import geopandas as gpd
import networkx as nx

from app.utils.config import METRIC_COLUMNS, DEFAULT_WEIGHTS
from app.utils.logging import get_logger
from app.utils.errors import AnalysisError
from app.utils.crs import calculate_geodesic_distance_m
from app.services.network_service import (
    map_points_to_network_nodes,
    calculate_shortest_network_distance_to_facilities
)

logger = get_logger(__name__)

def compute_grid_accessibility(
    grid: gpd.GeoDataFrame,
    facilities: Dict[str, gpd.GeoDataFrame],
    road_graph: Optional[nx.MultiDiGraph] = None,
    weights_config: Optional[Dict[str, float]] = None,
    use_network: bool = True
) -> gpd.GeoDataFrame:
    """
    Compute distances from each grid cell to nearest Hospital, School, and Bus Stop,
    then calculate a composite accessibility score (0 to 100).
    """
    try:
        if grid is None or grid.empty:
            raise AnalysisError("Analysis grid is empty or uninitialized.")
            
        start_t = time.time()
        result_grid = grid.copy()
        
        # Prepare centroids
        centroids = result_grid.geometry.centroid
        lats = centroids.y.values
        lons = centroids.x.values
        
        # Map nodes if road graph is available and requested
        has_network = use_network and (road_graph is not None) and (len(road_graph.nodes) > 0)
        grid_nodes = None
        if has_network:
            grid_nodes = map_points_to_network_nodes(road_graph, lats, lons)
            
        # Calculate distances for each service type
        for service_name, col_name in METRIC_COLUMNS.items():
            fac_gdf = facilities.get(service_name)
            result_grid[col_name] = np.nan
            
            if fac_gdf is None or fac_gdf.empty:
                logger.info(f"No facilities present for '{service_name}' in study area.")
                continue
                
            if has_network and grid_nodes is not None and len(grid_nodes) == len(result_grid):
                dists = calculate_shortest_network_distance_to_facilities(
                    road_graph, grid_nodes, fac_gdf, centroids
                )
                result_grid[col_name] = dists
            else:
                # Geodesic calculation
                fac_pts = fac_gdf.to_crs(4326).geometry.representative_point()
                fac_lats = fac_pts.y.values
                fac_lons = fac_pts.x.values
                
                dists = np.zeros(len(result_grid))
                for i in range(len(result_grid)):
                    c_lat, c_lon = lats[i], lons[i]
                    min_d = min(
                        calculate_geodesic_distance_m(c_lat, c_lon, fac_lats[j], fac_lons[j])
                        for j in range(len(fac_lats))
                    )
                    dists[i] = min_d
                result_grid[col_name] = dists
                
        # Normalize weights
        weights = weights_config or DEFAULT_WEIGHTS
        active_weights = {}
        total_w = 0.0
        
        for service_name, col_name in METRIC_COLUMNS.items():
            if col_name in result_grid.columns and result_grid[col_name].notna().any():
                w = weights.get(service_name, DEFAULT_WEIGHTS.get(service_name, 0.33))
                active_weights[service_name] = w
                total_w += w
                
        if total_w > 0:
            # Normalize active weights to sum to 1.0
            norm_weights = {k: v / total_w for k, v in active_weights.items()}
            
            score_acc = np.zeros(len(result_grid))
            for service_name, weight in norm_weights.items():
                col_name = METRIC_COLUMNS[service_name]
                col_vals = result_grid[col_name]
                max_val = col_vals.max()
                
                if max_val and max_val > 0:
                    # Normalized component: 1 = right at facility (dist 0), 0 = maximum distance
                    comp = 1.0 - (col_vals / max_val)
                else:
                    comp = np.ones(len(result_grid))
                score_acc += weight * comp.fillna(0.0)
                
            result_grid["accessibility_score"] = np.round(score_acc * 100.0, 1)
        else:
            result_grid["accessibility_score"] = np.nan
            
        duration = time.time() - start_t
        logger.info(f"Accessibility computed for {len(result_grid)} cells in {duration:.2f}s.")
        return result_grid
        
    except AnalysisError:
        raise
    except Exception as e:
        logger.error(f"Accessibility calculation failed: {e}")
        raise AnalysisError(f"Accessibility calculation failed: {str(e)}")
