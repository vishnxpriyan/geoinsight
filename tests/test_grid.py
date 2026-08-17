import pytest
import geopandas as gpd
from shapely.geometry import box
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../backend")))

from app.services.grid_service import generate_spatial_grid

def test_grid_generation():
    # Box around Trichy
    poly = box(78.65, 10.75, 78.75, 10.85)
    boundary = gpd.GeoDataFrame(geometry=[poly], crs="EPSG:4326")
    
    grid = generate_spatial_grid(boundary, grid_size_m=1000)
    assert not grid.empty
    assert len(grid) > 10
    assert "grid_id" in grid.columns
    assert grid.geometry.iloc[0].is_valid
    assert grid.crs.to_string() == "EPSG:4326"
