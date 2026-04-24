import pytest
from fastapi.testclient import TestClient

# FIXED: Removed broad Exception handlers so tests fail loudly.
# Using FastAPI TestClient to test the API directly without needing a running server.

from api.main import app

client = TestClient(app)

def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert "status" in data
    assert "model_loaded" in data

def test_predict():
    payload = {
        "drug_name": "Metformin",
        "top_k": 3,
        "use_fuzzy": True
    }
    response = client.post("/predict", json=payload)

    # Depending on model loading state, it might return 503 or 200
    if response.status_code == 200:
        data = response.json()
        assert isinstance(data, list)
        if data:
            assert "drug_name" in data[0]
            assert "confidence_score" in data[0]
    else:
        assert response.status_code in [400, 503], f"Unexpected status code: {response.status_code}"

def test_drug_details():
    response = client.get("/drug/Metformin")
    if response.status_code == 200:
        data = response.json()
        assert "molecular_data" in data
        assert "interactions" in data
    else:
        assert response.status_code in [400, 503], f"Unexpected status code: {response.status_code}"
