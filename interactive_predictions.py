import torch
import pandas as pd
import json
from pathlib import Path
import sys

def main():
    print("=" * 70)
    print(" DRUG REPURPOSING AI - INTERACTIVE MODE")
    print("=" * 70)

    # Setup paths
    BASE_DIR = Path(__file__).parent
    DATA_DIR = BASE_DIR / 'data'
    MODEL_DIR = BASE_DIR / 'model'
    
    # Load mappings
    print("Loading entity mappings...")
    try:
        with open(MODEL_DIR / "entity_to_id.json", 'r') as f:
            entity_to_id = json.load(f)
        with open(MODEL_DIR / "relation_to_id.json", 'r') as f:
            relation_to_id = json.load(f)
    except FileNotFoundError:
        print("Error: Model mappings not found. Please train the model first.")
        return

    # Load model
    print("Loading trained model...")
    try:
        model_path = MODEL_DIR / "trained_model" / "trained_model.pkl"
        model = torch.load(model_path, map_location='cpu', weights_only=False)
        model.eval()
    except FileNotFoundError:
        print("Error: Trained model not found.")
        return

    # Load disease list for filtering
    print("Loading disease database...")
    try:
        repodb = pd.read_csv(DATA_DIR / "repodb_clean.csv")
        all_diseases = set(repodb['ind_name'].str.strip().tolist())
        # Filter to only diseases that exist in our KG
        valid_diseases = [d for d in all_diseases if d in entity_to_id]
        valid_disease_ids = torch.tensor([entity_to_id[d] for d in valid_diseases], dtype=torch.long)
        print(f"Loaded {len(valid_diseases)} target diseases.")
    except Exception as e:
        print(f"Warning: Could not load disease database ({e}). Predictions will include all entities.")
        valid_diseases = list(entity_to_id.keys())
        valid_disease_ids = torch.tensor(list(entity_to_id.values()), dtype=torch.long)

    relation_id = relation_to_id.get('treats')
    if relation_id is None:
        print("Error: 'treats' relation not found in model.")
        return

    print("\n" + "=" * 70)
    print(" Model is ready! Type a drug name to see repurposing candidates.")
    print(" Type 'quit' or 'exit' to stop.")
    print("=" * 70)

    # Interactive Loop
    while True:
        drug_name = input("\nEnter Drug Name: ").strip()
        
        if drug_name.lower() in ['quit', 'exit']:
            break
            
        if not drug_name:
            continue

        # Handle case-insensitive search if exact match fails
        if drug_name not in entity_to_id:
            # Try to find close matches
            matches = [k for k in entity_to_id.keys() if drug_name.lower() in k.lower()]
            if matches:
                print(f"Drug '{drug_name}' not found. Did you mean:")
                for m in matches[:5]:
                    print(f" - {m}")
                continue
            else:
                print(f"Drug '{drug_name}' not found in Knowledge Graph.")
                continue

        drug_id = entity_to_id[drug_name]
        
        # Prepare triples for all diseases
        num_candidates = len(valid_disease_ids)
        triples = torch.zeros((num_candidates, 3), dtype=torch.long)
        triples[:, 0] = drug_id
        triples[:, 1] = relation_id
        triples[:, 2] = valid_disease_ids

        # Score
        print("Generating predictions...")
        with torch.no_grad():
            scores = model.score_hrt(triples).squeeze().tolist()
            
        if isinstance(scores, float): scores = [scores]
        
        # Create results dataframe
        results = pd.DataFrame({
            'disease': valid_diseases,
            'score': scores
        }).sort_values('score', ascending=False)

        # Normalize scores
        min_s, max_s = results['score'].min(), results['score'].max()
        if max_s != min_s:
            results['normalized_score'] = (results['score'] - min_s) / (max_s - min_s)
        else:
            results['normalized_score'] = 1.0

        print(f"\nTop 10 Repurposing Candidates for {drug_name}:")
        print("-" * 60)
        print(results[['disease', 'normalized_score']].head(10).to_string(index=False))
        print("-" * 60)

if __name__ == "__main__":
    main()
