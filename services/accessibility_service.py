"""
Accessibility calculation service

This module computes accessibility metrics for each grid cell using actual
road-network distances from OpenStreetMap.
"""

import networkx as nx
import numpy as np
import osmnx as ox
import time
from utils.config import METRIC_COLUMNS
from utils.helpers import normalize_weights
from utils.logging import get_logger
from utils.errors import AnalysisError

logger = get_logger(__name__)


def calculate_accessibility(grid, facilities, graph, weights):
    """
    Calculate accessibility scores for each grid cell.
    
    Computes road-network distances from each grid centroid to the nearest
    facility of each service type (hospital, school, bus stop), then combines
    into a weighted accessibility score.
    
    Args:
        grid: GeoDataFrame of analysis grid cells (EPSG:4326)
        facilities: dict of GeoDataFrames with service facilities
        graph: NetworkX graph from OSM (road network)
        weights: dict of service weights {service: weight}
        
    Returns:
        GeoDataFrame: Grid with accessibility columns and scores
        
    Raises:
        AnalysisError: If calculation fails
    """
    try:
        logger.info("Starting accessibility calculation...")
        start_time = time.time()
        
        out = grid.copy()
        
        # Get grid centroids in projected coordinates for network analysis
        centroids = out.to_crs(3857).centroid.to_crs(4326)
        
        # Map each grid to nearest road node
        logger.info("Mapping grid cells to road network...")
        grid_nodes = ox.distance.nearest_nodes(graph, centroids.x.values, centroids.y.values)
        
        # Calculate distance to each service type
        for service, col in METRIC_COLUMNS.items():
            logger.info(f"Calculating {service} accessibility...")
            
            frame = facilities.get(service)
            out[col] = np.nan
            out[f"nearest_{service.lower().replace(' ', '_')}"] = None
            
            if frame is None or frame.empty:
                logger.info(f"No {service} facilities found")
                continue
            
            try:
                # Get facility positions
                points = frame.to_crs(4326).geometry.representative_point()
                facility_nodes = ox.distance.nearest_nodes(graph, points.x.values, points.y.values)
                
                # For each grid cell, find distance to nearest facility
                for index, node in enumerate(grid_nodes):
                    try:
                        # Calculate distances from this grid to all facilities
                        lengths = nx.single_source_dijkstra_path_length(
                            graph,
                            node,
                            weight="length"
                        )
                        
                        # Find nearest facility
                        pairs = [
                            (lengths[n], i)
                            for i, n in enumerate(facility_nodes)
                            if n in lengths
                        ]
                        
                        if pairs:
                            distance, facility_i = min(pairs)
                            out.loc[out.index[index], col] = distance
                            out.loc[out.index[index], f"nearest_{service.lower().replace(' ', '_')}"] = str(facility_i)
                    except Exception as e:
                        logger.debug(f"Could not calculate distance for grid {index}: {str(e)}")
                        
            except Exception as e:
                logger.warning(f"Error processing {service} facilities: {str(e)}")
                continue
        
        # Calculate weighted accessibility score
        logger.info("Calculating weighted accessibility score...")
        
        active = {
            s: weights.get(s, 0)
            for s, c in METRIC_COLUMNS.items()
            if out[c].notna().any()
        }
        
        if active:
            active = normalize_weights(active)
            score = np.zeros(len(out))
            
            for service, weight in active.items():
                col = METRIC_COLUMNS[service]
                maximum = out[col].max()
                
                # Normalize so closer = higher score
                if maximum and maximum > 0:
                    component = 1 - (out[col] / maximum)
                else:
                    component = 1
                
                score += weight * component.fillna(0)
            
            out["accessibility_score"] = score * 100
            logger.info("Accessibility score calculated successfully")
        else:
            out["accessibility_score"] = np.nan
            logger.warning("No accessibility scores calculated (no active services)")
        
        elapsed = time.time() - start_time
        logger.info(f"Accessibility calculation completed in {elapsed:.2f}s")
        
        return out
        
    except Exception as e:
        logger.error(f"Accessibility calculation failed: {str(e)}")
        raise AnalysisError(f"Could not calculate accessibility: {str(e)}")
