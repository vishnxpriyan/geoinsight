"""
Reports & Data Download API Endpoints
Generates PDF, CSV, and GeoJSON exports of analysis results.
"""

import io
import json
import time
from fastapi import APIRouter, HTTPException, Response
from app.services.report_service import generate_pdf_report
from app.services.state_manager import state
from app.utils.logging import get_logger

logger = get_logger(__name__)
router = APIRouter(prefix="/api/reports", tags=["Reports & Exports"])

@router.get("/summary")
def get_project_summary():
    """Get high-level summary metadata of current analysis session."""
    return state.to_summary_dict()

@router.get("/download/pdf")
def download_pdf_report():
    """Download executive PDF report generated via ReportLab."""
    try:
        session_dict = {
            "study_area_label": state.study_area_label or "Undefined Study Area",
            "grid": state.grid_gdf,
            "osm_counts": {k: len(v) for k, v in state.osm_layers.items() if v is not None and not v.empty},
            "candidates": state.candidates_gdf
        }
        
        pdf_bytes = generate_pdf_report(session_dict)
        
        filename = f"GeoInsight_Report_{time.strftime('%Y%m%d_%H%M%S')}.pdf"
        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={"Content-Disposition": f"attachment; filename={filename}"}
        )
    except Exception as e:
        logger.error(f"Failed to generate PDF: {e}")
        raise HTTPException(status_code=500, detail=f"PDF generation failed: {str(e)}")

@router.get("/download/grid-csv")
def download_grid_csv():
    """Download analysis grid attributes as CSV."""
    if state.grid_gdf is None or state.grid_gdf.empty:
        raise HTTPException(status_code=400, detail="Grid not generated.")
        
    df_export = state.grid_gdf.drop(columns=["geometry"], errors="ignore")
    csv_str = df_export.to_csv(index=False)
    
    filename = f"GeoInsight_Grid_{time.strftime('%Y%m%d_%H%M%S')}.csv"
    return Response(
        content=csv_str,
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )

@router.get("/download/candidates-csv")
def download_candidates_csv():
    """Download candidate recommendation sites as CSV."""
    if state.candidates_gdf is None or state.candidates_gdf.empty:
        raise HTTPException(status_code=400, detail="No candidate recommendations generated.")
        
    df_export = state.candidates_gdf.drop(columns=["geometry"], errors="ignore")
    csv_str = df_export.to_csv(index=False)
    
    filename = f"GeoInsight_Candidates_{time.strftime('%Y%m%d_%H%M%S')}.csv"
    return Response(
        content=csv_str,
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )

@router.get("/download/geojson")
def download_complete_geojson():
    """Download analysis grid with all calculated indicators as GeoJSON."""
    if state.grid_gdf is None or state.grid_gdf.empty:
        raise HTTPException(status_code=400, detail="Grid not generated.")
        
    geojson_str = state.grid_gdf.to_json()
    filename = f"GeoInsight_Grid_{time.strftime('%Y%m%d_%H%M%S')}.geojson"
    return Response(
        content=geojson_str,
        media_type="application/geo+json",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )
