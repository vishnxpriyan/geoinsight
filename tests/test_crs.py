import pytest
import geopandas as gpd
from shapely.geometry import Point, Polygon
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../backend")))

from app.utils.crs import get_projected_crs, calculate_geodesic_distance_m, reproject_to_wgs84

def test_crs_projection_estimation():
    # Point near Trichy, India (Lat ~10.79, Lon ~78.70)
    gdf = gpd.GeoDataFrame(geometry=[Point(78.7047, 10.7905)], crs="EPSG:4326")
    proj_crs = get_projected_crs(gdf)
    assert proj_crs is not None
    assert "EPSG" in proj_crs or "UTM" in proj_crs

def test_geodesic_distance_calculation():
    # Distance between two points ~1 degree apart latitude (~111 km)
    dist = calculate_geodesic_distance_m(10.0, 78.0, 11.0, 78.0)
    assert 110_000 < dist < 112_000

def test_wgs84_reprojection():
    gdf = gpd.GeoDataFrame(geometry=[Point(8761376, 1209388)], crs="EPSG:3857")
    wgs84_gdf = reproject_to_wgs84(gdf)
    assert wgs84_gdf.crs.to_string() == "EPSG:4326"
