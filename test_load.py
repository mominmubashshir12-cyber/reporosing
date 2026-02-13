import torch
import os
import pandas as pd
import numpy as np
from pykeen.triples import TriplesFactory
from pykeen.models import RotatE

import json

model_path = r"c:\Users\USER\drug_repurposing_ai\model\trained_model\trained_model.pkl"
json_path = r"c:\Users\USER\drug_repurposing_ai\model\entity_to_id.json"

print(f"Testing JSON load from: {json_path}")
try:
    with open(json_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    print(f"Success! Loaded {len(data)} items from JSON")
except Exception as e:
    print(f"JSON failed: {e}")

print(f"Testing load from: {model_path}")

try:
    # Attempt to load with weights_only=False (default safe load might be blocking pickle)
    # But for now just standard load
    obj = torch.load(model_path, map_location='cpu')
    print("Success! Loaded object type:", type(obj))
except Exception as e:
    print("Failed to load:")
    print(e)
    import traceback
    traceback.print_exc()

print("Testing TriplesFactory...")
triples_path = r"c:\Users\USER\drug_repurposing_ai\data\drug_disease_triples.tsv"
try:
    tf = TriplesFactory.from_path(triples_path)
    print(f"Success! Loaded {tf.num_triples} triples")
except Exception as e:
    print(f"Triples failed: {e}")
