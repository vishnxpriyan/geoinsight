"""
Validation utilities for user datasets, coordinates, geometries, and ML inputs.
"""

from typing import List, Dict, Any, Optional
import pandas as pd
import geopandas as gpd
from app.utils.logging import get_logger

logger = get_logger(__name__)

def validate_dataframe_content(
    df: pd.DataFrame, 
    required_columns: Optional[List[str]] = None
) -> Dict[str, Any]:
    """
    Validate a Pandas DataFrame or GeoDataFrame against strict data quality metrics.
    """
    required = required_columns or []
    row_count = len(df)
    missing_cols = [col for col in required if col not in df.columns]
    null_count = int(df.isna().sum().sum())
    duplicate_rows = int(df.duplicated().sum())
    
    messages = []
    warnings = []
    
    if row_count == 0:
        messages.append("Dataset contains 0 rows.")
    
    if missing_cols:
        messages.append(f"Required columns missing: {', '.join(missing_cols)}")
        
    if duplicate_rows > 0:
        warnings.append(f"Found {duplicate_rows} duplicate rows.")
        
    invalid_geometries = 0
    crs_info = None
    
    if isinstance(df, gpd.GeoDataFrame):
        crs_info = df.crs.to_string() if df.crs else "None (Missing CRS)"
        if df.crs is None:
            messages.append("Spatial dataset is missing CRS information.")
        
        if "geometry" in df.columns and df.geometry.notna().any():
            invalid_mask = ~df.geometry.is_valid
            invalid_geometries = int(invalid_mask.sum())
            if invalid_geometries > 0:
                warnings.append(f"{invalid_geometries} geometries are topologically invalid or empty.")
    
    is_valid = len(messages) == 0 and row_count > 0
    
    return {
        "is_valid": is_valid,
        "records": row_count,
        "columns": list(df.columns),
        "missing_columns": missing_cols,
        "null_count": null_count,
        "duplicate_count": duplicate_rows,
        "invalid_geometries": invalid_geometries,
        "crs": crs_info,
        "messages": messages,
        "warnings": warnings
    }

def validate_coordinates(
    df: pd.DataFrame, 
    lat_col: str, 
    lon_col: str
) -> List[str]:
    """Validate numeric latitude and longitude columns and their global ranges."""
    errors = []
    if lat_col not in df.columns or lon_col not in df.columns:
        return [f"Coordinate columns '{lat_col}' and/or '{lon_col}' not found in dataset."]
    
    lat_vals = pd.to_numeric(df[lat_col], errors="coerce")
    lon_vals = pd.to_numeric(df[lon_col], errors="coerce")
    
    if lat_vals.isna().any() or lon_vals.isna().any():
        errors.append("Coordinate columns contain non-numeric or missing values.")
        
    if ((lat_vals < -90) | (lat_vals > 90)).any():
        errors.append("Latitude values exceed valid range [-90, +90].")
        
    if ((lon_vals < -180) | (lon_vals > 180)).any():
        errors.append("Longitude values exceed valid range [-180, +180].")
        
    return errors
