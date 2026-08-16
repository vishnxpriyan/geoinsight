import io
import pandas as pd
import geopandas as gpd
from utils.validation import validate_coordinate_columns

def read_uploaded(upload):
    name = upload.name.lower()
    if name.endswith(".csv"): return pd.read_csv(upload)
    return gpd.read_file(upload)

def csv_to_points(frame, lat, lon, value):
    errors = validate_coordinate_columns(frame, lat, lon)
    if errors: raise ValueError(" ".join(errors))
    result = gpd.GeoDataFrame(frame.copy(), geometry=gpd.points_from_xy(frame[lon], frame[lat]), crs="EPSG:4326")
    result[value] = pd.to_numeric(result[value], errors="coerce")
    if result[value].isna().any(): raise ValueError("Population column contains missing or non-numeric values.")
    return result
