import requests
import json
import time

BASE_URL = "http://localhost:8000"

def test_health():
    print("\nTesting GET /health...")
    try:
        response = requests.get(f"{BASE_URL}/health")
        print(f"Status: {response.status_code}")
        print(f"Response: {response.json()}")
        assert response.status_code == 200
        assert "status" in response.json()
    except Exception as e:
        print(f"FAILED: {e}")

def test_predict():
    print("\nTesting POST /predict...")
    payload = {
        "drug_name": "Metformin",
        "top_k": 3,
        "use_fuzzy": True
    }
    try:
        response = requests.post(f"{BASE_URL}/predict", json=payload)
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"Response (first item): {data[0] if data else 'Empty list'}")
            assert isinstance(data, list)
            if data:
                assert "drug_name" in data[0]
                assert "confidence_score" in data[0]
        else:
            print(f"Error: {response.text}")
    except Exception as e:
        print(f"FAILED: {e}")

def test_drug_details():
    print("\nTesting GET /drug/Metformin...")
    try:
        response = requests.get(f"{BASE_URL}/drug/Metformin")
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print("Response Keys:", data.keys())
            assert "molecular_data" in data
            assert "interactions" in data
            
            interactions = data.get("interactions", [])
            print(f"Interactions found: {len(interactions)}")
            if interactions:
                print(f"First interaction: {interactions[0]}")
        else:
            print(f"Error: {response.text}")
    except Exception as e:
        print(f"FAILED: {e}")

if __name__ == "__main__":
    print("Waiting for API to be ready...")
    # Simple retry loop
    for i in range(5):
        try:
            requests.get(f"{BASE_URL}/health")
            break
        except:
            time.sleep(2)
            print(f"Retrying connection ({i+1}/5)...")
    
    test_health()
    test_predict()
    test_drug_details()
