import os
from pathlib import Path

try:
    from dotenv import load_dotenv
    load_dotenv()
except ModuleNotFoundError:
    pass

# Base Paths
BASE_DIR = Path(__file__).resolve().parent.parent.parent
DATA_DIR = BASE_DIR / "app" / "data"
CACHE_DIR = BASE_DIR / "cache"
LOGS_DIR = BASE_DIR / "logs"

DATA_DIR.mkdir(parents=True, exist_ok=True)
CACHE_DIR.mkdir(parents=True, exist_ok=True)
LOGS_DIR.mkdir(parents=True, exist_ok=True)

# Application Configuration
APP_NAME = os.getenv("APP_NAME", "GeoInsight AI")
APP_VERSION = os.getenv("APP_VERSION", "1.0.0")
DEBUG = os.getenv("DEBUG", "false").lower() == "true"
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
CORS_ORIGINS = os.getenv("CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173,http://localhost:3000,http://127.0.0.1:3000").split(",")

# OpenStreetMap Configuration
OSM_USER_AGENT = os.getenv("OSM_USER_AGENT", "GeoInsightAI/1.0 (Public Service Accessibility & Infrastructure Planning System)")
OSM_TIMEOUT = int(os.getenv("OSM_TIMEOUT", "180"))
OSM_CACHE_ENABLED = os.getenv("OSM_CACHE_ENABLED", "true").lower() == "true"
OSM_REQUEST_DELAY = int(os.getenv("OSM_REQUEST_DELAY", "1"))

# Grid Configuration
DEFAULT_GRID_SIZE = int(os.getenv("DEFAULT_GRID_SIZE", "1000"))

# Accessibility Thresholds (metres)
DEFAULT_HOSPITAL_THRESHOLD_KM = float(os.getenv("DEFAULT_HOSPITAL_THRESHOLD_KM", "5.0"))
DEFAULT_SCHOOL_THRESHOLD_KM = float(os.getenv("DEFAULT_SCHOOL_THRESHOLD_KM", "3.0"))
DEFAULT_BUS_THRESHOLD_KM = float(os.getenv("DEFAULT_BUS_THRESHOLD_KM", "2.0"))
DEFAULT_POPULATION_THRESHOLD = int(os.getenv("DEFAULT_POPULATION_THRESHOLD", "5000"))

# Default Service Weights (Percentage)
DEFAULT_HOSPITAL_WEIGHT = float(os.getenv("DEFAULT_HOSPITAL_WEIGHT", "50.0"))
DEFAULT_SCHOOL_WEIGHT = float(os.getenv("DEFAULT_SCHOOL_WEIGHT", "30.0"))
DEFAULT_BUS_WEIGHT = float(os.getenv("DEFAULT_BUS_WEIGHT", "20.0"))

# ML Configuration
ML_MIN_SAMPLES = int(os.getenv("ML_MIN_SAMPLES", "20"))
ML_TEST_SIZE = float(os.getenv("ML_TEST_SIZE", "0.25"))
ML_RANDOM_STATE = int(os.getenv("ML_RANDOM_STATE", "42"))

# Network Configuration
DEFAULT_NETWORK_TYPE = os.getenv("DEFAULT_NETWORK_TYPE", "drive")
NETWORK_CACHE_DIR = CACHE_DIR / "networks"
NETWORK_CACHE_DIR.mkdir(parents=True, exist_ok=True)

# CRS Configuration
WGS84_CRS = "EPSG:4326"
UTM_CRS_FALLBACK = "EPSG:3857"

# Service Tags for OSMnx/Overpass
SERVICE_TAGS = {
    "Hospital": {"amenity": ["hospital", "clinic"]},
    "School": {"amenity": ["school", "college", "kindergarten"]},
    "Bus Stop": {"highway": "bus_stop", "public_transport": ["platform", "stop_position"]}
}
ALL_SERVICE_NAMES = list(SERVICE_TAGS.keys())

METRIC_COLUMNS = {
    "Hospital": "hospital_distance_m",
    "School": "school_distance_m",
    "Bus Stop": "bus_stop_distance_m"
}

DEFAULT_WEIGHTS = {
    "Hospital": DEFAULT_HOSPITAL_WEIGHT / 100.0,
    "School": DEFAULT_SCHOOL_WEIGHT / 100.0,
    "Bus Stop": DEFAULT_BUS_WEIGHT / 100.0
}
