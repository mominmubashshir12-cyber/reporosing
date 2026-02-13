"""
Drug Repurposing Prediction Script
Generates top disease candidates for Metformin using trained RotatE model
"""
import torch
import pandas as pd
from pykeen.models import RotatE
import json

print("=== Drug Repurposing AI ===")

# Load mappings
print("Loading entity mappings...")
with open(r"c:\Users\USER\drug_repurposing_ai\model\entity_to_id.json", 'r') as f:
    entity_to_id = json.load(f)
    
with open(r"c:\Users\USER\drug_repurposing_ai\model\relation_to_id.json", 'r') as f:
    relation_to_id = json.load(f)

print(f"Loaded {len(entity_to_id)} entities and {len(relation_to_id)} relations")

# Load model
print("Loading trained model...")
model = torch.load(r"c:\Users\USER\drug_repurposing_ai\model\trained_model\trained_model.pkl", 
                   map_location='cpu',
                   weights_only=False)  # Allow unpickling of PyKEEN model objects
model.eval()
print("Model loaded successfully")

# Load disease list
print("Loading RepoDB data...")
repodb = pd.read_csv(r"c:\Users\USER\drug_repurposing_ai\data\repodb_clean.csv")
all_diseases = set(repodb['ind_name'].str.strip().tolist())
print(f"Found {len(all_diseases)} diseases")

# Prepare prediction
drug_name = "Metformin"
print(f"\nGenerating predictions for: {drug_name}")

if drug_name not in entity_to_id:
    print(f"Error: {drug_name} not found in knowledge graph")
    exit(1)

# Get IDs
drug_id = entity_to_id[drug_name]
relation_id = relation_to_id['treats']

# Filter diseases that exist in our graph
diseases = [e for e in entity_to_id.keys() if e in all_diseases]
disease_ids = [entity_to_id[d] for d in diseases]

print(f"Scoring {len(diseases)} candidate diseases...")

# Create triples tensor
triples = torch.zeros((len(disease_ids), 3), dtype=torch.long)
triples[:, 0] = drug_id
triples[:, 1] = relation_id
triples[:, 2] = torch.tensor(disease_ids, dtype=torch.long)

# Score
with torch.no_grad():
    scores = model.score_hrt(triples).squeeze().tolist()

# Process results
if isinstance(scores, float):
    scores = [scores]

results = pd.DataFrame({
    'disease': diseases,
    'score': scores
}).sort_values('score', ascending=False)

# Normalize
min_s, max_s = results['score'].min(), results['score'].max()
if max_s != min_s:
    results['normalized_score'] = (results['score'] - min_s) / (max_s - min_s)
else:
    results['normalized_score'] = 1.0

# Display
print(f"\n{'='*60}")
print(f"Top 10 Repurposing Candidates for {drug_name}:")
print(f"{'='*60}")
print(results[['disease', 'normalized_score']].head(10).to_string(index=False))
print(f"{'='*60}")
