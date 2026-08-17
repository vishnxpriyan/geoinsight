"""
Data Upload and Ingestion API Endpoints
Accepts CSV, GeoJSON, GeoPackage, Shapefile (zip), and Excel datasets.
"""

import os
import io
import uuid
import json
import time
from typing import Optional, List
from fastapi import APIRouter, HTTPException, UploadFile, File, Form
import pandas as pd
import geopandas as gpd
from shapely.geometry import Point

from app.services.state_manager import state
from app.utils.config import DATA_DIR
from app.utils.validation import validate_dataframe_content, validate_coordinates
from app.utils.logging import get_logger

logger = get_logger(__name__)
router = APIRouter(prefix="/api/data", tags=["Data Upload & Datasets"])

@router.post("/upload")
async def upload_dataset(
    file: UploadFile = File(...),
    dataset_type: str = Form("population"),  # 'population', 'land', 'ml_training', 'other'
    lat_col: Optional[str] = Form(None),
    lon_col: Optional[str] = Form(None)
):
    """
    Upload real spatial or tabular datasets (CSV, Excel, GeoJSON, GeoPackage).
    Performs automatic column inspection, geometry checks, and CRS detection.
    """
    filename = file.filename.lower()
    contents = await file.read()
    
    dataset_id = f"ds_{uuid.uuid4().hex[:8]}"
    df = None
    gdf = None
    
    try:
        if filename.endswith(".csv"):
            df = pd.read_csv(io.BytesIO(contents))
        elif filename.endswith((".xlsx", ".xls")):
            df = pd.read_excel(io.BytesIO(contents))
        elif filename.endswith((".geojson", ".json")):
            gdf = gpd.read_file(io.BytesIO(contents))
            df = gdf
        elif filename.endswith((".gpkg", ".zip")):
            temp_path = DATA_DIR / f"{dataset_id}_{file.filename}"
            with open(temp_path, "wb") as f:
                f.write(contents)
            gdf = gpd.read_file(str(temp_path))
            df = gdf
        else:
            raise HTTPException(status_code=400, detail="Unsupported format. Upload CSV, Excel, GeoJSON, or GeoPackage.")
            
        # If coordinates provided for flat CSV/Excel, build GeoDataFrame
        if gdf is None and lat_col and lon_col and lat_col in df.columns and lon_col in df.columns:
            coord_errors = validate_coordinates(df, lat_col, lon_col)
            if not coord_errors:
                gdf = gpd.GeoDataFrame(
                    df.copy(),
                    geometry=gpd.points_from_xy(df[lon_col], df[lat_col]),
                    crs="EPSG:4326"
                )
                
        # Validate content
        validation_report = validate_dataframe_content(gdf if gdf is not None else df)
        
        # Store in state
        dataset_record = {
            "id": dataset_id,
            "name": file.filename,
            "type": dataset_type,
            "records": len(df),
            "columns": list(df.columns),
            "is_spatial": gdf is not None,
            "crs": gdf.crs.to_string() if (gdf is not None and gdf.crs) else None,
            "df": df,
            "gdf": gdf,
            "validation": validation_report,
            "uploaded_at": time.strftime("%Y-%m-%d %H:%M:%S"),
            "lat_col": lat_col,
            "lon_col": lon_col
        }
        
        state.uploaded_datasets[dataset_id] = dataset_record
        
        # Preview rows (first 5)
        preview_rows = df.head(5).to_dict(orient="records")
        # Clean non-serializable objects for JSON preview
        for row in preview_rows:
            if "geometry" in row:
                row["geometry"] = str(row["geometry"])
                
        return {
            "dataset_id": dataset_id,
            "name": file.filename,
            "type": dataset_type,
            "records": len(df),
            "columns": list(df.columns),
            "is_spatial": gdf is not None,
            "crs": dataset_record["crs"],
            "validation": validation_report,
            "preview": preview_rows
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to process upload {file.filename}: {e}")
        raise HTTPException(status_code=422, detail=f"Failed to parse uploaded file: {str(e)}")

@router.get("/list")
def list_uploaded_datasets():
    """List all currently loaded user datasets."""
    items = []
    for k, v in state.uploaded_datasets.items():
        items.append({
            "id": v["id"],
            "name": v["name"],
            "type": v["type"],
            "records": v["records"],
            "columns": v["columns"],
            "is_spatial": v["is_spatial"],
            "crs": v["crs"],
            "uploaded_at": v["uploaded_at"],
            "is_valid": v["validation"]["is_valid"]
        })
    return {"datasets": items, "count": len(items)}

@router.get("/{dataset_id}/columns")
def get_dataset_columns(dataset_id: str):
    """Retrieve column names, types, and sample statistics for a specific dataset."""
    if dataset_id not in state.uploaded_datasets:
        raise HTTPException(status_code=404, detail="Dataset not found.")
    ds = state.uploaded_datasets[dataset_id]
    df = ds["df"]
    
    col_details = []
    for c in df.columns:
        if c != "geometry":
            col_details.append({
                "column": c,
                "type": str(df[c].dtype),
                "null_count": int(df[c].isna().sum()),
                "unique_count": int(df[c].nunique()),
                "is_numeric": pd.api.types.is_numeric_dtype(df[c])
            })
    return {
        "id": dataset_id,
        "name": ds["name"],
        "columns": col_details,
        "records": len(df)
    }
