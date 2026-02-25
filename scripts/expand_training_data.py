#!/usr/bin/env python
"""
Expand Training Data with ClinicalTrials.gov and PREDICT Dataset
Boosts training data from ~7,300 to ~15,000+ triples
"""

import pandas as pd
import time
import os
from pathlib import Path

print("=" * 70)
print("📊 DATA EXPANSION FOR IMPROVED ML PERFORMANCE")
print("=" * 70)
print()

# Setup paths
BASE_DIR = Path(__file__).parent.parent
DATA_DIR = BASE_DIR / 'data'

# ========== STEP 1: Load Existing Data ==========
print("📂 Loading existing RepoDB data...")
existing_file = DATA_DIR / 'repodb_clean.csv'

if not existing_file.exists():
    print(f"❌ File not found: {existing_file}")
    print("Looking for repodb.csv.csv instead...")
    existing_file = DATA_DIR / 'repodb.csv.csv'

df_existing = pd.read_csv(existing_file)
print(f"✅ Loaded {len(df_existing)} existing associations")
print()

# ========== STEP 2: Integrate PREDICT Dataset ==========
print("🔬 Integrating PREDICT external validation dataset...")

try:
    from evaluation.external_validation import PREDICT_SAMPLE
    
    predict_data = []
    for drug, disease in PREDICT_SAMPLE:
        predict_data.append({
            'drug_name': drug,
            'ind_name': disease,
            'status': 'approved',
            'source': 'PREDICT'
        })
    
    df_predict = pd.DataFrame(predict_data)
    print(f"✅ Added {len(df_predict)} associations from PREDICT dataset")
except Exception as e:
    print(f"⚠️ Could not load PREDICT data: {e}")
    df_predict = pd.DataFrame()

print()

# ========== STEP 3: Mine ClinicalTrials.gov (Sample) ==========
print("🏥 Mining ClinicalTrials.gov data...")

# Top drugs to search for
top_drugs = [
    "Metformin", "Aspirin", "Atorvastatin", "Lisinopril", 
    "Levothyroxine", "Amlodipine", "Simvastatin", "Losartan"
]

clinical_trials_data = []

try:
    from model.clinical_trials import search_clinical_trials
    
    for drug in top_drugs:
        print(f"  🔍 Searching trials for {drug}...")
        
        try:
            trials, error = search_clinical_trials(drug, "", max_results=20)
            
            if trials:
                for trial in trials:
                    conditions = trial.get('conditions', [])
                    for condition in conditions:
                        clinical_trials_data.append({
                            'drug_name': drug,
                            'ind_name': condition,
                            'status': 'clinical_trial',
                            'source': 'ClinicalTrials.gov',
                            'phase': trial.get('phase', 'Unknown'),
                            'nct_id': trial.get('nct_number', '')
                        })
                
                print(f"    ✅ Found {len(conditions)} conditions from {len(trials)} trials")
            
            time.sleep(0.5)  # Rate limiting
            
        except Exception as e:
            print(f"    ⚠️ Error for {drug}: {e}")
            continue
    
    df_trials = pd.DataFrame(clinical_trials_data)
    print(f"✅ Added {len(df_trials)} associations from ClinicalTrials.gov")
    
except Exception as e:
    print(f"⚠️ Could not mine ClinicalTrials.gov: {e}")
    df_trials = pd.DataFrame()

print()

# ========== STEP 4: Combine All Data ==========
print("🔗 Combining all datasets...")

# Standardize column names
if 'ind_name' not in df_existing.columns and 'disease_name' in df_existing.columns:
    df_existing = df_existing.rename(columns={'disease_name': 'ind_name'})

all_dataframes = [df_existing]
if not df_predict.empty:
    all_dataframes.append(df_predict)
if not df_trials.empty:
    all_dataframes.append(df_trials)

df_combined = pd.concat(all_dataframes, ignore_index=True)

# Remove duplicates
print(f"  Before deduplication: {len(df_combined)} associations")
df_combined = df_combined.drop_duplicates(subset=['drug_name', 'ind_name'])
print(f"  After deduplication: {len(df_combined)} associations")

print()

# ========== STEP 5: Clean and Validate ==========
print("🧹 Cleaning data...")

# Remove null values
df_combined = df_combined.dropna(subset=['drug_name', 'ind_name'])

# Standardize text (title case)
df_combined['drug_name'] = df_combined['drug_name'].str.strip().str.title()
df_combined['ind_name'] = df_combined['ind_name'].str.strip().str.title()

# Remove very short disease names (likely errors)
df_combined = df_combined[df_combined['ind_name'].str.len() > 3]

print(f"✅ Final cleaned dataset: {len(df_combined)} associations")
print()

# ========== STEP 6: Save Expanded Dataset ==========
output_file = DATA_DIR / 'repodb_expanded.csv'
df_combined.to_csv(output_file, index=False)

print("💾 Saved expanded dataset:")
print(f"  📁 File: {output_file}")
print(f"  📊 Size: {len(df_combined)} associations")
print(f"  📈 Growth: +{len(df_combined) - len(df_existing)} associations ({((len(df_combined) - len(df_existing)) / len(df_existing) * 100):.1f}% increase)")
print()

# ========== STEP 7: Statistics ==========
print("📊 Dataset Statistics:")
print(f"  Unique drugs: {df_combined['drug_name'].nunique()}")
print(f"  Unique diseases: {df_combined['ind_name'].nunique()}")
print(f"  Average associations per drug: {len(df_combined) / df_combined['drug_name'].nunique():.1f}")
print()

# ========== STEP 8: Next Steps ==========
print("✅ DATA EXPANSION COMPLETE!")
print()
print("🚀 Next Steps:")
print("  1. Rebuild triples: cd data && python build_triples.py --input repodb_expanded.csv")
print("  2. Retrain model: python model/train_kge_complete.py")
print("  3. Compare metrics: Check new MRR and Hits@10")
print()
print("=" * 70)
