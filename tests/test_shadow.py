import pytest
import geopandas as gpd
import pandas as pd
from shapely.geometry import Point, box
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../backend")))

from app.services.shadow_service import detect_service_shadows

def test_shadow_classification():
    cells = [box(0, 0, 1, 1), box(1, 1, 2, 2)]
    grid = gpd.GeoDataFrame({
        "grid_id": ["GRID_0001", "GRID_0002"],
        "hospital_distance_m": [1500.0, 7500.0],
        "school_distance_m": [1000.0, 4500.0],
        "bus_stop_distance_m": [500.0, 3200.0],
        "geometry": cells
    }, crs="EPSG:4326")
    
    thresholds = {
        "hospital_threshold_m": 5000.0,
        "school_threshold_m": 3000.0,
        "bus_threshold_m": 2000.0
    }
    
    classified = detect_service_shadows(grid, thresholds=thresholds)
    assert "classification" in classified.columns
    assert classified.loc[0, "classification"] == "Good"
    assert classified.loc[1, "classification"] == "Service Shadow"
    assert "classification_reason" in classified.columns
