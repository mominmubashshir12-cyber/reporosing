from pydantic import BaseModel
from typing import List, Optional, Dict, Any

class PredictionRequest(BaseModel):
    drug_name: str
    top_k: int = 10
    use_fuzzy: bool = True

class PredictionResult(BaseModel):
    drug_name: str
    disease_name: str
    confidence_score: float
    confidence_level: str

class DrugInfo(BaseModel):
    name: str
    molecular_data: Optional[Dict[str, Any]] = None
    side_effects: Optional[Dict[str, Any]] = None
    interactions: Optional[List[Dict[str, Any]]] = None

class HealthCheck(BaseModel):
    status: str
    model_loaded: bool
