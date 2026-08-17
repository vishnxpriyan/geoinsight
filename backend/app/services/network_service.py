"""
Network Analysis Service
Maps grid centroids and facilities to OSM road network nodes and calculates network shortest path distances.
"""

from typing import Dict, Any, List, Optional
import osmnx as ox
import networkx as nx
import numpy as np
import geopandas as gpd
from shapely.geometry import Point
from app.utils.logging import get_logger
from app.utils.crs import calculate_geodesic_distance_m

logger = get_logger(__name__)

def map_points_to_network_nodes(
    graph: nx.MultiDiGraph,
    points_lat: np.ndarray,
    points_lon: np.ndarray
) -> np.ndarray:
    """Map array of latitude/longitude coordinates to nearest road network graph nodes."""
    try:
        nodes = ox.distance.nearest_nodes(graph, X=points_lon, Y=points_lat)
        return np.array(nodes)
    except Exception as e:
        logger.warning(f"Error mapping points to network nodes: {e}")
        return np.array([])

def calculate_shortest_network_distance_to_facilities(
    graph: nx.MultiDiGraph,
    origin_nodes: np.ndarray,
    facility_gdf: gpd.GeoDataFrame,
    fallback_centroids: gpd.GeoSeries
) -> np.ndarray:
    """
    Calculate shortest road network distance from each origin node to the nearest facility.
    Falls back gracefully to geodesic ellipsoidal distance if node is disconnected or routing fails.
    """
    if facility_gdf is None or facility_gdf.empty:
        return np.full(len(origin_nodes), np.nan)
        
    try:
        facility_points = facility_gdf.to_crs(4326).geometry.representative_point()
        fac_lats = facility_points.y.values
        fac_lons = facility_points.x.values
        
        # Map facility points to road network nodes
        facility_nodes = ox.distance.nearest_nodes(graph, X=fac_lons, Y=fac_lats)
        facility_nodes_set = set(facility_nodes)
        
        distances = np.full(len(origin_nodes), np.nan)
        
        for i, orig_node in enumerate(origin_nodes):
            try:
                # Dijkstra shortest path lengths from this origin node
                lengths = nx.single_source_dijkstra_path_length(graph, orig_node, weight="length")
                
                # Check distances to all facility nodes
                reachable_dists = [lengths[fn] for fn in facility_nodes_set if fn in lengths]
                
                if reachable_dists:
                    distances[i] = min(reachable_dists)
                else:
                    # Fallback to nearest geodesic distance
                    orig_pt = fallback_centroids.iloc[i]
                    geo_dists = [
                        calculate_geodesic_distance_m(orig_pt.y, orig_pt.x, fac_lats[j], fac_lons[j])
                        for j in range(len(fac_lats))
                    ]
                    distances[i] = min(geo_dists)
            except Exception:
                # Geodesic fallback
                orig_pt = fallback_centroids.iloc[i]
                geo_dists = [
                    calculate_geodesic_distance_m(orig_pt.y, orig_pt.x, fac_lats[j], fac_lons[j])
                    for j in range(len(fac_lats))
                ]
                distances[i] = min(geo_dists) if geo_dists else np.nan
                
        return distances
        
    except Exception as e:
        logger.warning(f"Network calculation failed, falling back to geodesic: {e}")
        # Geodesic fallback for all
        distances = np.full(len(origin_nodes), np.nan)
        facility_points = facility_gdf.to_crs(4326).geometry.representative_point()
        for i in range(len(origin_nodes)):
            orig_pt = fallback_centroids.iloc[i]
            geo_dists = [
                calculate_geodesic_distance_m(orig_pt.y, orig_pt.x, pt.y, pt.x)
                for pt in facility_points
            ]
            distances[i] = min(geo_dists) if geo_dists else np.nan
        return distances
