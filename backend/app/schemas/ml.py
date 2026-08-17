from typing import Optional, Dict, Any, List
from pydantic import BaseModel, Field

class MLTrainRequest(BaseModel):
    dataset_id: str
    feature_columns: List[str]
    target_column: str
    model_type: str = Field(default="Random Forest", description="'Decision Tree', 'Random Forest', or 'Logistic Regression'")
    test_size: float = Field(default=0.25, ge=0.1, le=0.5)

class MLMetricsSummary(BaseModel):
    model_type: str
    accuracy: float
    precision: float
    recall: float
    f1_score: float
    confusion_matrix: List[List[int]]
    classes: List[Any]
    n_train_samples: int
    n_test_samples: int
    classification_report: str
    training_timestamp: str

class MLTrainResponse(BaseModel):
    model_id: str
    metrics: MLMetricsSummary
    feature_importances: Optional[List[Dict[str, Any]]] = None

class MLPredictRequest(BaseModel):
    model_id: str

class MLPredictResponse(BaseModel):
    predicted_cells_count: int
    prediction_distribution: Dict[str, int]
    mean_confidence: float
    grid_geojson: Dict[str, Any]
