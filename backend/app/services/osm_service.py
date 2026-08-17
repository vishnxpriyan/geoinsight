"""
OpenStreetMap Retrieval Service
Downloads actual OSM points of interest (Hospitals, Schools, Bus Stops) and Road Networks with local caching.
"""

from typing import Dict, Any, Optional, List
import time
import os
import hashlib
import json
import osmnx as ox
import geopandas as gpd
import networkx as nx
from shapely.geometry import Polygon, MultiPolygon

from app.utils.config import (
    SERVICE_TAGS, OSM_TIMEOUT, OSM_USER_AGENT, OSM_CACHE_ENABLED,
    CACHE_DIR, NETWORK_CACHE_DIR
)
from app.utils.logging import get_logger
from app.utils.errors import NetworkError, DataError

logger = get_logger(__name__)

# Configure OSMnx
ox.settings.user_agent = OSM_USER_AGENT
ox.settings.timeout = OSM_TIMEOUT
ox.settings.use_cache = OSM_CACHE_ENABLED
ox.settings.log_console = False

def _get_polygon_hash(polygon: Polygon) -> str:
    """Generate a stable SHA256 hash for boundary caching."""
    geom_wkt = polygon.wkt
    return hashlib.sha256(geom_wkt.encode("utf-8")).hexdigest()[:16]

def fetch_features_for_boundary(
    boundary: gpd.GeoDataFrame,
    tags: Dict[str, Any],
    service_name: str
) -> gpd.GeoDataFrame:
    """
    Fetch OSM features matching tags inside boundary.
    """
    try:
        if boundary is None or boundary.empty:
            raise DataError("Study area boundary is missing.")
            
        geom = boundary.geometry.iloc[0]
        logger.info(f"Querying OSM features for '{service_name}' with tags {tags}...")
        
        features = ox.features_from_polygon(geom, tags)
        
        if features is None or features.empty:
            logger.info(f"No OSM features found for '{service_name}'.")
            return gpd.GeoDataFrame(geometry=[], crs="EPSG:4326")
            
        result = features.reset_index(drop=True).to_crs(4326)
        
        # Ensure clean geometry
        result = result[result.geometry.notna() & result.geometry.is_valid].copy()
        
        # Keep useful columns if available
        keep_cols = ["geometry", "name", "amenity", "highway", "public_transport", "operator", "building"]
        existing_cols = [c for c in keep_cols if c in result.columns]
        result = result[existing_cols] if existing_cols else result[["geometry"]]
        
        logger.info(f"Retrieved {len(result)} records for '{service_name}' from OSM.")
        return result
        
    except Exception as e:
        logger.warning(f"OSM feature query for '{service_name}' encountered: {e}")
        # Return empty GeoDataFrame if none found or tag unavailable
        return gpd.GeoDataFrame(geometry=[], crs="EPSG:4326")

def fetch_road_network_graph(boundary: gpd.GeoDataFrame) -> nx.MultiDiGraph:
    """
    Download or load cached drivable road network graph from OSM for boundary.
    """
    try:
        if boundary is None or boundary.empty:
            raise DataError("Boundary is missing for road network extraction.")
            
        geom = boundary.geometry.iloc[0]
        poly_hash = _get_polygon_hash(geom)
        graph_cache_path = NETWORK_CACHE_DIR / f"graph_{poly_hash}.graphml"
        
        if OSM_CACHE_ENABLED and graph_cache_path.exists():
            logger.info(f"Loading road network from cache: {graph_cache_path}")
            return ox.load_graphml(str(graph_cache_path))
            
        logger.info("Fetching drivable road network graph from OpenStreetMap...")
        graph = ox.graph_from_polygon(
            geom,
            network_type="drive",
            simplify=True,
            retain_all=False
        )
        
        if graph is None or len(graph.nodes) == 0:
            raise NetworkError("No road network nodes found within the study boundary.")
            
        if OSM_CACHE_ENABLED:
            try:
                ox.save_graphml(graph, str(graph_cache_path))
            except Exception as e:
                logger.warning(f"Could not write graph cache: {e}")
                
        logger.info(f"Road network graph constructed: {len(graph.nodes)} nodes, {len(graph.edges)} edges.")
        return graph
        
    except NetworkError:
        raise
    except Exception as e:
        logger.error(f"Failed to fetch road network: {e}")
        raise NetworkError(f"Could not retrieve road network from OSM: {str(e)}")

def fetch_all_osm_data(
    boundary: gpd.GeoDataFrame,
    services_to_fetch: Optional[List[str]] = None,
    fetch_roads: bool = True
) -> Dict[str, Any]:
    """
    Retrieve all requested OSM service facilities, supporting infrastructure, and road graph.
    """
    services = services_to_fetch or ["Hospital", "School", "Bus Stop"]
    result: Dict[str, Any] = {
        "boundary": boundary,
        "retrieved_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "source": "OpenStreetMap (Overpass API / OSMnx)"
    }
    
    for service_name in services:
        if service_name in SERVICE_TAGS:
            result[service_name] = fetch_features_for_boundary(boundary, SERVICE_TAGS[service_name], service_name)
            
    # Supporting infrastructure
    result["buildings"] = fetch_features_for_boundary(boundary, {"building": True}, "Buildings")
    result["parks"] = fetch_features_for_boundary(boundary, {"leisure": "park"}, "Parks")
    result["water"] = fetch_features_for_boundary(boundary, {"natural": "water"}, "Water Bodies")
    
    if fetch_roads:
        try:
            result["roads"] = fetch_road_network_graph(boundary)
        except Exception as e:
            logger.warning(f"Road network unavailable: {e}")
            result["roads"] = None
    else:
        result["roads"] = None
        
    return result
