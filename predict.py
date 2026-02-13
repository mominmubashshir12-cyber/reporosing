import torch
import os
import pandas as pd
import numpy as np
from pykeen.triples import TriplesFactory
from pykeen.models import RotatE
import json
import warnings
warnings.filterwarnings("ignore")

# HARDCODED PATHS
BASE_DIR = r"c:\Users\USER\drug_repurposing_ai"
DATA_DIR = r"c:\Users\USER\drug_repurposing_ai\data"
MODEL_DIR = r"c:\Users\USER\drug_repurposing_ai\model"

model_path = r"c:\Users\USER\drug_repurposing_ai\model\trained_model\trained_model.pkl"
json_path = r"c:\Users\USER\drug_repurposing_ai\model\entity_to_id.json"
relation_json_path = r"c:\Users\USER\drug_repurposing_ai\model\relation_to_id.json"

print(f"Testing JSON load from: {json_path}", flush=True)
try:
    with open(json_path, 'r', encoding='utf-8') as f:
        entity_to_id = json.load(f)
    print(f"Success! Loaded {len(entity_to_id)} entities", flush=True)
    
    with open(relation_json_path, 'r', encoding='utf-8') as f:
        relation_to_id = json.load(f)
    print(f"Success! Loaded {len(relation_to_id)} relations", flush=True)
except Exception as e:
    print(f"JSON failed: {e}", flush=True)
    exit(1)

print(f"Testing load from: {model_path}", flush=True)
try:
    model = torch.load(model_path, map_location='cpu')
    print("Success! Loaded object type:", type(model), flush=True)
except Exception as e:
    print("Failed to load:", flush=True)
    print(e, flush=True)
    exit(1)

model.eval()

# NEW: Loading RepoDB
repodb_path = os.path.join(DATA_DIR, 'repodb_clean.csv')
print(f"Testing RepoDB load from: {repodb_path}", flush=True)
try:
    repodb = pd.read_csv(repodb_path)
    print(f"Success! Loaded {len(repodb)} rows", flush=True)
    all_diseases = set(repodb['ind_name'].str.strip().tolist())
    print(f"Extracted {len(all_diseases)} unique diseases", flush=True)
except Exception as e:
    print(f"RepoDB load failed: {e}", flush=True)
    exit(1)
