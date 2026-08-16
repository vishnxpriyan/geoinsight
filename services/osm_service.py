import osmnx as ox
import geopandas as gpd
import time
from utils.config import SERVICE_TAGS
from utils.logging import get_logger
from utils.errors import LocationError, DataError, NetworkError

logger = get_logger(__name__)


def geocode_boundary(query):
    """
    Geocode a place query to get administrative boundary.
    
    Args:
        query: Place name query (e.g., "Trichy, Tamil Nadu, India")
        
    Returns:
        GeoDataFrame: Boundary geometry in EPSG:4326
        
    Raises:
        LocationError: If geocoding fails
    """
    try:
        logger.info(f"Geocoding location: {query}")
        area = ox.geocode_to_gdf(query)
        
        if area is None or area.empty:
            raise LocationError(f"No administrative boundary found for '{query}'")
        
        result = area[["geometry"]].to_crs(4326)
        logger.info(f"Successfully geocoded: {query}")
        return result
        
    except LocationError:
        raise
    except Exception as e:
        logger.error(f"Geocoding failed for '{query}': {str(e)}")
        raise LocationError(f"Could not geocode '{query}'. Verify the place name and try again.")


def boundary_from_point(lat, lon, distance_m):
    """
    Create a circular study area buffer around coordinates.
    
    Args:
        lat: Latitude (WGS84)
        lon: Longitude (WGS84)
        distance_m: Buffer radius in metres
        
    Returns:
        GeoDataFrame: Study area boundary
        
    Raises:
        LocationError: If coordinates are invalid
    """
    try:
        if not (-90 <= lat <= 90):
            raise LocationError(f"Invalid latitude: {lat} (must be between -90 and 90)")
        if not (-180 <= lon <= 180):
            raise LocationError(f"Invalid longitude: {lon} (must be between -180 and 180)")
        if distance_m <= 0:
            raise LocationError(f"Study radius must be positive (got {distance_m}m)")
        
        from shapely.geometry import Point
        
        logger.info(f"Creating study area buffer: ({lat}, {lon}) radius {distance_m}m")
        
        area = gpd.GeoDataFrame(geometry=[Point(lon, lat)], crs="EPSG:4326")
        area = area.to_crs(3857)
        area = area.buffer(distance_m).to_frame("geometry").set_crs(3857).to_crs(4326)
        
        logger.info(f"Study area created: {area.geometry.area.iloc[0]:.2f} m²")
        return area
        
    except LocationError:
        raise
    except Exception as e:
        logger.error(f"Failed to create boundary from point: {str(e)}")
        raise LocationError(f"Could not create study area: {str(e)}")


def fetch_features(boundary, tags, timeout=180):
    """
    Fetch features from OpenStreetMap for the boundary.
    
    Args:
        boundary: GeoDataFrame with boundary geometry
        tags: OSM tags dictionary
        timeout: Request timeout in seconds
        
    Returns:
        GeoDataFrame: Features in EPSG:4326
        
    Raises:
        NetworkError: If OSM/Overpass request fails
        DataError: If no data is returned
    """
    try:
        logger.info(f"Fetching OSM features with tags: {tags}")
        
        if boundary.empty or boundary.geometry.empty:
            raise DataError("Study area boundary is empty")
        
        # Set timeout for OSM
        ox.settings.timeout = timeout
        
        features = ox.features_from_polygon(boundary.geometry.iloc[0], tags)
        
        if features is None or features.empty:
            logger.info(f"No features found for tags: {tags}")
            return gpd.GeoDataFrame(geometry=[], crs="EPSG:4326")
        
        result = features.reset_index(drop=True).to_crs(4326)
        logger.info(f"Successfully retrieved {len(result)} features")
        return result
        
    except Exception as e:
        logger.error(f"OSM feature retrieval failed: {str(e)}")
        if "timeout" in str(e).lower() or "connection" in str(e).lower():
            raise NetworkError(f"OpenStreetMap server did not respond in time. Try again.")
        raise NetworkError(f"Could not retrieve data from OpenStreetMap: {str(e)}")


def fetch_live_data(boundary, service, timeout=180):
    """
    Fetch all live OpenStreetMap data for analysis.
    
    Args:
        boundary: GeoDataFrame with study area boundary
        service: Service type ("Hospital", "School", "Bus Stop", or "All Services")
        timeout: Request timeout in seconds
        
    Returns:
        dict: Dictionary with service layers and supporting data
        
    Raises:
        NetworkError: If major data retrieval fails
    """
    try:
        logger.info(f"Starting live data retrieval for service: {service}")
        
        output = {"boundary": boundary}
        
        # Fetch services
        service_names = list(SERVICE_TAGS) if service == "All Services" else [service]
        
        for name in service_names:
            try:
                logger.info(f"Fetching {name}...")
                output[name] = fetch_features(boundary, SERVICE_TAGS[name], timeout)
                logger.info(f"{name}: {len(output[name])} records")
            except Exception as e:
                logger.warning(f"Failed to fetch {name}: {str(e)}")
                output[name] = gpd.GeoDataFrame(geometry=[], crs="EPSG:4326")
        
        # Fetch supporting infrastructure
        logger.info("Fetching supporting infrastructure...")
        
        supporting_tags = {
            "buildings": {"building": True},
            "parks": {"leisure": "park"},
            "water": {"natural": "water"}
        }
        
        for key, tags in supporting_tags.items():
            try:
                output[key] = fetch_features(boundary, tags, timeout)
            except Exception as e:
                logger.warning(f"Failed to fetch {key}: {str(e)}")
                output[key] = gpd.GeoDataFrame(geometry=[], crs="EPSG:4326")
        
        # Fetch road network (critical)
        logger.info("Fetching road network...")
        try:
            ox.settings.timeout = timeout
            output["roads"] = ox.graph_from_polygon(
                boundary.geometry.iloc[0],
                network_type="drive",
                simplify=True
            )
            logger.info("Road network successfully retrieved")
        except Exception as e:
            logger.error(f"Road network retrieval failed: {str(e)}")
            raise NetworkError(f"Could not retrieve road network: {str(e)}")
        
        logger.info("Live data retrieval completed successfully")
        return output
        
    except NetworkError:
        raise
    except Exception as e:
        logger.error(f"Live data retrieval failed: {str(e)}")
        raise NetworkError(f"Live data retrieval failed: {str(e)}")

