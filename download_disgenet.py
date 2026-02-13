import requests
import os
import sys

# Configuration
API_URL = "https://api.disgenet.com/api/v1/gda/summary"
OUTPUT_DIR = os.path.join(os.path.dirname(__file__), 'data')
OUTPUT_FILE = os.path.join(OUTPUT_DIR, "disgenet_gene_disease.tsv")
API_KEY = "ea06858e-7a40-44b7-a56d-c732cebcb263" # Using the key provided by the user in terminal history

def download_data():
    if not os.path.exists(OUTPUT_DIR):
        print(f"Creating directory: {OUTPUT_DIR}")
        os.makedirs(OUTPUT_DIR, exist_ok=True)

    print(f"Starting download from {API_URL}...")
    
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "accept": "application/json" # Changed to json as per common API defaults, or we can check if tsv is supported by content-type
    }
    
    # The user was trying to get TSV, let's see if the API supports it via params or headers. 
    # Based on their snippet: format="tsv" in params.
    params = {
        "format": "tsv",
        "limit": 10000,
        "min_score": 0.3
    }

    try:
        response = requests.get(API_URL, headers=headers, params=params, stream=True)
        response.raise_for_status()
        
        print(f"Writing data to {OUTPUT_FILE}...")
        with open(OUTPUT_FILE, "wb") as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)
        
        print("Success! Download completed.")
        file_size = os.path.getsize(OUTPUT_FILE)
        print(f"File size: {file_size / 1024:.2f} KB")

    except requests.exceptions.RequestException as e:
        print(f"Error downloading data: {e}")
        if hasattr(e, 'response') and e.response is not None:
            print(f"Response status: {e.response.status_code}")
            print(f"Response text: {e.response.text}")

if __name__ == "__main__":
    download_data()
