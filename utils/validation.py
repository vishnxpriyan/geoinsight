import pandas as pd
import geopandas as gpd

def validate_dataframe(frame, required=None):
    required = required or []
    report = {"records": len(frame), "missing_columns": [c for c in required if c not in frame.columns],
              "null_values": int(frame.isna().sum().sum()), "duplicates": int(frame.duplicated().sum()), "valid": True, "messages": []}
    if frame.empty: report["messages"].append("Dataset is empty.")
    if report["missing_columns"]: report["messages"].append("Required columns missing: " + ", ".join(report["missing_columns"]))
    if isinstance(frame, gpd.GeoDataFrame):
        if frame.crs is None: report["messages"].append("CRS is missing; set it before analysis.")
        invalid = int((~frame.geometry.is_valid).sum()) if frame.geometry.notna().any() else len(frame)
        report["invalid_geometries"] = invalid
        if invalid: report["messages"].append(f"{invalid} invalid or missing geometries.")
    report["valid"] = not report["messages"] and not report["duplicates"]
    return report

def validate_coordinate_columns(frame, lat, lon):
    errors = []
    if not lat or not lon: return ["Latitude and longitude columns are required."]
    latitude, longitude = pd.to_numeric(frame[lat], errors="coerce"), pd.to_numeric(frame[lon], errors="coerce")
    if latitude.isna().any() or longitude.isna().any(): errors.append("Coordinates contain missing or non-numeric values.")
    if ((latitude.abs() > 90) | (longitude.abs() > 180)).any(): errors.append("Coordinates are outside valid ranges.")
    return errors
