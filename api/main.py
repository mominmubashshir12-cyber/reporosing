import sys
import os

# Add parent directory to sys.path to import 'model'
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import logger

# 🚨 CRITICAL FIXES FOR TORCH/WINDOWS HANGS 🚨
os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"

from fastapi import FastAPI, HTTPException, Depends
from typing import List
from api.schemas import PredictionRequest, PredictionResult, HealthCheck, DrugInfo
from model.database import init_db

# Initialize DB
init_db()

# Import Model Logic
try:
    from model.predict import get_repurposing_candidates
    from model.molecular_info import get_molecular_info
    from model.side_effects import get_side_effects
    from model.drug_interactions import get_all_interactions
    MODEL_LOADED = True
except ImportError as e:
    logger.error(f"Failed to load model modules: {e}")
    MODEL_LOADED = False

app = FastAPI(
    title="DrugRepur AI API",
    description="REST API for Drug Repurposing Knowledge Graph",
    version="1.0.0"
)

@app.get("/health", response_model=HealthCheck)
async def health_check():
    """Check system status."""
    return {
        "status": "healthy" if MODEL_LOADED else "degraded",
        "model_loaded": MODEL_LOADED
    }

@app.post("/predict", response_model=List[PredictionResult])
async def predict_outcomes(request: PredictionRequest):
    """
    Get repurposing candidates for a given drug.
    """
    if not MODEL_LOADED:
        raise HTTPException(status_code=503, detail="Model not loaded")
    
    candidates, error = get_repurposing_candidates(
        request.drug_name, 
        top_k=request.top_k, 
        use_fuzzy=request.use_fuzzy
    )
    
    if error:
        raise HTTPException(status_code=400, detail=error)
    
    results = []
    if candidates is not None:
        for _, row in candidates.iterrows():
            results.append({
                "drug_name": request.drug_name, # or row['drug']
                "disease_name": row['disease'],
                "confidence_score": float(row['score']),
                "confidence_level": row['confidence']
            })
            
    return results

@app.get("/drug/{name}", response_model=DrugInfo)
async def get_drug_details(name: str):
    """
    Get molecular info, side effects, and interactions for a drug.
    """
    if not MODEL_LOADED:
        raise HTTPException(status_code=503, detail="Model not loaded")
        
    mol_data, _ = get_molecular_info(name)
    side_effects, _ = get_side_effects(name)
    
    # Get interactions
    interactions_data, _ = get_all_interactions(name)
    interactions = []
    
    if interactions_data:
        # Transform dict structure to list for API
        for severity in ['major', 'moderate']:
            for drug, desc in interactions_data.get(severity, {}).items():
                interactions.append({
                    "drug": drug,
                    "severity": severity,
                    "description": desc
                })
    
    return {
        "name": name,
        "molecular_data": mol_data,
        "side_effects": side_effects,
        "interactions": interactions
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
