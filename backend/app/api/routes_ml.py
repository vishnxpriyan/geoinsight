"""
Machine Learning Model Training & Evaluation API Endpoints
"""

import uuid
import json
import time
from typing import Optional
from fastapi import APIRouter, HTTPException
from app.schemas.ml import (
    MLTrainRequest, MLTrainResponse, MLMetricsSummary, MLPredictRequest, MLPredictResponse
)
from app.services.ml_service import train_service_classifier
from app.services.state_manager import state
from app.utils.errors import MLError, DataError
from app.utils.logging import get_logger

logger = get_logger(__name__)
router = APIRouter(prefix="/api/ml", tags=["Machine Learning"])

@router.post("/train", response_model=MLTrainResponse)
def train_model(payload: MLTrainRequest):
    """
    Train a machine learning classifier on real uploaded labelled data.
    """
    if payload.dataset_id not in state.uploaded_datasets:
        raise HTTPException(status_code=404, detail=f"Dataset '{payload.dataset_id}' not found.")
        
    ds = state.uploaded_datasets[payload.dataset_id]
    df = ds["df"]
    
    try:
        model, metrics, feature_importances = train_service_classifier(
            df=df,
            feature_cols=payload.feature_columns,
            target_col=payload.target_column,
            model_type=payload.model_type,
            test_size=payload.test_size
        )
        
        model_id = f"ml_{uuid.uuid4().hex[:8]}"
        state.trained_models[model_id] = {
            "id": model_id,
            "model": model,
            "metrics": metrics,
            "feature_importances": feature_importances,
            "feature_columns": payload.feature_columns,
            "target_column": payload.target_column,
            "model_type": payload.model_type,
            "trained_at": time.strftime("%Y-%m-%d %H:%M:%S")
        }
        state.active_model_id = model_id
        
        return MLTrainResponse(
            model_id=model_id,
            metrics=MLMetricsSummary(**metrics),
            feature_importances=feature_importances
        )
        
    except (DataError, MLError) as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
    except Exception as e:
        logger.error(f"Training error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/models")
def list_trained_models():
    """List all trained ML models and their evaluation metrics."""
    models_list = []
    for k, v in state.trained_models.items():
        models_list.append({
            "model_id": v["id"],
            "model_type": v["model_type"],
            "target_column": v["target_column"],
            "features": v["feature_columns"],
            "metrics": v["metrics"],
            "trained_at": v["trained_at"]
        })
    return {"models": models_list, "active_model_id": state.active_model_id}

@router.post("/predict", response_model=MLPredictResponse)
def apply_ml_prediction(payload: MLPredictRequest):
    """Apply a trained model to predict service shadow classification across analysis grid cells."""
    if payload.model_id not in state.trained_models:
        raise HTTPException(status_code=404, detail=f"Model '{payload.model_id}' not found.")
        
    if state.grid_gdf is None or state.grid_gdf.empty:
        raise HTTPException(status_code=400, detail="Grid not generated.")
        
    m_info = state.trained_models[payload.model_id]
    model = m_info["model"]
    features = m_info["feature_columns"]
    
    missing_feats = [f for f in features if f not in state.grid_gdf.columns]
    if missing_feats:
        raise HTTPException(
            status_code=422,
            detail=f"Grid cells are missing features required by model: {', '.join(missing_feats)}"
        )
        
    try:
        X_grid = state.grid_gdf[features].dropna()
        if len(X_grid) == 0:
            raise HTTPException(status_code=400, detail="No grid cells have complete feature values for prediction.")
            
        preds = model.predict(X_grid)
        probs = model.predict_proba(X_grid) if hasattr(model, "predict_proba") else None
        
        state.grid_gdf.loc[X_grid.index, "ml_prediction"] = preds
        if probs is not None:
            state.grid_gdf.loc[X_grid.index, "ml_confidence"] = probs.max(axis=1).round(3)
        else:
            state.grid_gdf.loc[X_grid.index, "ml_confidence"] = 1.0
            
        pred_dist = state.grid_gdf["ml_prediction"].value_counts().to_dict()
        mean_conf = float(state.grid_gdf["ml_confidence"].mean())
        
        geojson = json.loads(state.grid_gdf.to_json())
        
        return MLPredictResponse(
            predicted_cells_count=len(X_grid),
            prediction_distribution={str(k): int(v) for k, v in pred_dist.items()},
            mean_confidence=round(mean_conf, 3),
            grid_geojson=geojson
        )
        
    except Exception as e:
        logger.error(f"Inference error: {e}")
        raise HTTPException(status_code=500, detail=str(e))
