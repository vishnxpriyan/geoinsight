import os
try:
    from dotenv import load_dotenv
except ModuleNotFoundError:
    # A .env file is optional; the application still reads normal OS variables.
    def load_dotenv(*_args, **_kwargs):
        return False

# Load environment variables
load_dotenv()

# Application Configuration
APP_NAME = os.getenv("APP_NAME", "GeoInsight AI")
APP_VERSION = os.getenv("APP_VERSION", "1.0.0")

# OpenStreetMap Configuration
OSM_USER_AGENT = os.getenv("OSM_USER_AGENT", "GeoInsightAI/1.0")
OSM_TIMEOUT = int(os.getenv("OSM_TIMEOUT", "180"))
OSM_CACHE_ENABLED = os.getenv("OSM_CACHE_ENABLED", "true").lower() == "true"
OSM_REQUEST_DELAY = int(os.getenv("OSM_REQUEST_DELAY", "1"))

# Grid Configuration
DEFAULT_GRID_SIZE = int(os.getenv("DEFAULT_GRID_SIZE", "1000"))

# Accessibility Thresholds (metres)
DEFAULT_HOSPITAL_THRESHOLD_KM = float(os.getenv("DEFAULT_HOSPITAL_THRESHOLD_KM", "5"))
DEFAULT_SCHOOL_THRESHOLD_KM = float(os.getenv("DEFAULT_SCHOOL_THRESHOLD_KM", "3"))
DEFAULT_BUS_THRESHOLD_KM = float(os.getenv("DEFAULT_BUS_THRESHOLD_KM", "2"))
DEFAULT_POPULATION_THRESHOLD = int(os.getenv("DEFAULT_POPULATION_THRESHOLD", "5000"))

# Weights
DEFAULT_HOSPITAL_WEIGHT = int(os.getenv("DEFAULT_HOSPITAL_WEIGHT", "50"))
DEFAULT_SCHOOL_WEIGHT = int(os.getenv("DEFAULT_SCHOOL_WEIGHT", "30"))
DEFAULT_BUS_WEIGHT = int(os.getenv("DEFAULT_BUS_WEIGHT", "20"))

# ML Configuration
ML_MIN_SAMPLES = int(os.getenv("ML_MIN_SAMPLES", "20"))
ML_TEST_SIZE = float(os.getenv("ML_TEST_SIZE", "0.25"))
ML_RANDOM_STATE = int(os.getenv("ML_RANDOM_STATE", "42"))

# Network Configuration
DEFAULT_NETWORK_TYPE = os.getenv("DEFAULT_NETWORK_TYPE", "drive")
NETWORK_CACHE_DIR = os.getenv("NETWORK_CACHE_DIR", "./data/network_cache")

# Logging Configuration
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
LOG_FILE = os.getenv("LOG_FILE", "./logs/geoinsight.log")

# CRS Configuration
WGS84_CRS = "EPSG:4326"
UTM_CRS_FALLBACK = "EPSG:3857"

# Service Tags for OSM
SERVICE_TAGS = {
    "Hospital": {"amenity": ["hospital", "clinic"]},
    "School": {"amenity": "school"},
    "Bus Stop": {"highway": "bus_stop", "public_transport": "platform"},
}
ALL_SERVICE_NAMES = list(SERVICE_TAGS)

METRIC_COLUMNS = {
    "Hospital": "hospital_distance_m",
    "School": "school_distance_m",
    "Bus Stop": "bus_stop_distance_m"
}

# Default Weights
DEFAULT_WEIGHTS = {
    "Hospital": DEFAULT_HOSPITAL_WEIGHT / 100.0,
    "School": DEFAULT_SCHOOL_WEIGHT / 100.0,
    "Bus Stop": DEFAULT_BUS_WEIGHT / 100.0,
}
