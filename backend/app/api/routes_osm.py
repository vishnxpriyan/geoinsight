"""
OpenStreetMap Features API Endpoints
"""

import json
from fastapi import APIRouter, HTTPException
from app.schemas.osm import OSMFetchRequest, OSMStatusResponse
from app.services.osm_service import fetch_all_osm_data
from app.services.state_manager import state
from app.utils.errors import NetworkError, DataError
from app.utils.logging import get_logger

logger = get_logger(__name__)
router = APIRouter(prefix="/api/osm", tags=["OpenStreetMap"])

@router.post("/fetch", response_model=OSMStatusResponse)
def fetch_osm_features(payload: OSMFetchRequest):
    """
    Fetch authentic OpenStreetMap facilities (Hospitals, Schools, Bus Stops) and Road Network for the active boundary.
    """
    if state.boundary_gdf is None or state.boundary_gdf.empty:
        raise HTTPException(
            status_code=400,
            detail="No study area defined. Please select or search a study location first."
        )
        
    try:
        data = fetch_all_osm_data(
            state.boundary_gdf,
            services_to_fetch=payload.service_types,
            fetch_roads=payload.fetch_roads
        )
        
        # Save to state
        counts = {}
        layers_geojson = {}
        
        for k, v in data.items():
            if k not in ["boundary", "roads", "retrieved_at", "source"]:
                if v is not None and not v.empty:
                    state.osm_layers[k] = v
                    counts[k] = len(v)
                    layers_geojson[k] = json.loads(v.to_json())
                else:
                    state.osm_layers[k] = v
                    counts[k] = 0
                    layers_geojson[k] = {"type": "FeatureCollection", "features": []}
                    
        state.road_graph = data.get("roads")
        state.osm_metadata = {
            "retrieved_at": data["retrieved_at"],
            "source": data["source"]
        }
        
        node_count = len(state.road_graph.nodes) if state.road_graph is not None else 0
        edge_count = len(state.road_graph.edges) if state.road_graph is not None else 0
        
        return OSMStatusResponse(
            is_loaded=True,
            retrieved_at=data["retrieved_at"],
            source=data["source"],
            counts=counts,
            layers=layers_geojson,
            road_network_loaded=state.road_graph is not None,
            road_nodes_count=node_count,
            road_edges_count=edge_count
        )
        
    except (NetworkError, DataError) as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
    except Exception as e:
        logger.error(f"Error fetching OSM: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/status", response_model=OSMStatusResponse)
def get_osm_status():
    """Get current loaded OSM layers and road graph status."""
    is_loaded = len(state.osm_layers) > 0
    counts = {}
    layers = {}
    
    for k, v in state.osm_layers.items():
        if v is not None and not v.empty:
            counts[k] = len(v)
            layers[k] = json.loads(v.to_json())
        else:
            counts[k] = 0
            layers[k] = {"type": "FeatureCollection", "features": []}
            
    node_count = len(state.road_graph.nodes) if state.road_graph is not None else 0
    edge_count = len(state.road_graph.edges) if state.road_graph is not None else 0
    
    return OSMStatusResponse(
        is_loaded=is_loaded,
        retrieved_at=state.osm_metadata.get("retrieved_at"),
        source=state.osm_metadata.get("source", "OpenStreetMap"),
        counts=counts,
        layers=layers,
        road_network_loaded=state.road_graph is not None,
        road_nodes_count=node_count,
        road_edges_count=edge_count
    )
