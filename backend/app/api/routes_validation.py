"""
Data Validation API Endpoints
"""

from fastapi import APIRouter, HTTPException
from app.services.state_manager import state
from app.utils.validation import validate_dataframe_content

router = APIRouter(prefix="/api/data/validate", tags=["Data Validation"])

@router.get("/{dataset_id}")
def validate_specific_dataset(dataset_id: str):
    """Run full spatial, geometry, CRS, duplicate, and null validation on a dataset."""
    if dataset_id not in state.uploaded_datasets:
        raise HTTPException(status_code=404, detail="Dataset not found.")
    ds = state.uploaded_datasets[dataset_id]
    
    target_data = ds["gdf"] if ds["gdf"] is not None else ds["df"]
    report = validate_dataframe_content(target_data)
    
    return {
        "dataset_id": dataset_id,
        "dataset_name": ds["name"],
        "validation_report": report
    }

@router.get("/all")
def validate_all_datasets():
    """Validate all currently active datasets (OSM layers, boundary, user uploads)."""
    results = {}
    
    # Boundary
    if state.boundary_gdf is not None and not state.boundary_gdf.empty:
        results["study_boundary"] = validate_dataframe_content(state.boundary_gdf)
        
    # OSM layers
    for k, v in state.osm_layers.items():
        if v is not None and not v.empty:
            results[f"osm_{k.lower().replace(' ', '_')}"] = validate_dataframe_content(v)
            
    # User datasets
    for k, v in state.uploaded_datasets.items():
        target_data = v["gdf"] if v["gdf"] is not None else v["df"]
        results[f"upload_{v['name']}"] = validate_dataframe_content(target_data)
        
    return {"status": "success", "datasets_validated": len(results), "reports": results}
