import pandas as pd
import pubchempy as pcp
import time
from pathlib import Path
import os
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
import threading

# Thread-safe lock for writing results
write_lock = threading.Lock()

def fetch_single_drug(drug):
    """Fetch structure for a single drug."""
    try:
        compounds = pcp.get_compounds(drug, 'name')
        if compounds:
            c = compounds[0]
            return {
                'drug_name': drug,
                'pubchem_cid': c.cid,
                'smiles': c.isomeric_smiles,
                'formula': c.molecular_formula,
                'molecular_weight': c.molecular_weight,
                'iupac_name': c.iupac_name,
                'status': 'found'
            }
        else:
            return {
                'drug_name': drug,
                'pubchem_cid': None,
                'smiles': None,
                'formula': None,
                'molecular_weight': None,
                'iupac_name': None,
                'status': 'not_found'
            }
    except Exception as e:
        return {'drug_name': drug, 'status': 'error', 'error': str(e)}

def fetch_drug_structures():
    # Setup paths
    base_dir = Path(__file__).parent.parent
    data_dir = base_dir / 'data'
    input_file = data_dir / 'repodb_clean.csv'
    output_file = data_dir / 'drug_structures.csv'
    progress_file = data_dir / 'download_progress.txt' # Log file for monitoring
    
    print(f"📂 Reading drugs from {input_file}...")
    try:
        df = pd.read_csv(input_file)
        unique_drugs = sorted(df['drug_name'].unique())
        print(f"💊 Found {len(unique_drugs)} unique drugs to process")
    except Exception as e:
        print(f"❌ Error reading input file: {e}")
        return

    # Check for existing progress
    processed_drugs = set()
    results = []
    
    if output_file.exists():
        try:
            existing_df = pd.read_csv(output_file)
            processed_drugs = set(existing_df['drug_name'].unique())
            # We don't load all existing records into memory to avoid duplicates, we just append new ones
            print(f"✅ Found {len(processed_drugs)} drugs already processed")
        except:
            print("⚠️ Could not read existing output file, starting fresh")
            # Create header
            pd.DataFrame(columns=['drug_name', 'pubchem_cid', 'smiles', 'formula', 'molecular_weight', 'iupac_name']).to_csv(output_file, index=False)

    if not output_file.exists():
         pd.DataFrame(columns=['drug_name', 'pubchem_cid', 'smiles', 'formula', 'molecular_weight', 'iupac_name']).to_csv(output_file, index=False)

    # Filter drugs to process
    drugs_to_fetch = [d for d in unique_drugs if d not in processed_drugs]
    total_drugs = len(drugs_to_fetch)
    print(f"🔄 Fetching data for {total_drugs} drugs with 20 threads...")
    
    # Update progress file
    with open(progress_file, 'w') as f:
        f.write(f"0/{total_drugs}\n")

    completed = 0
    start_time = time.time()
    
    # Process in parallel
    with ThreadPoolExecutor(max_workers=20) as executor:
        future_to_drug = {executor.submit(fetch_single_drug, drug): drug for drug in drugs_to_fetch}
        
        batch_results = []
        
        for future in as_completed(future_to_drug):
            drug = future_to_drug[future]
            try:
                data = future.result()
                if data['status'] != 'error':
                    # Remove status field before saving
                    del data['status']
                    batch_results.append(data)
                else:
                    print(f"  ❌ Error fetching {drug}: {data['error']}")
            except Exception as exc:
                print(f"  ❌ Exception for {drug}: {exc}")
            
            completed += 1
            
            # Print progress every 10 items
            if completed % 10 == 0:
                elapsed = time.time() - start_time
                rate = completed / elapsed
                params = f"{completed}/{total_drugs} ({completed/total_drugs:.1%}) - {rate:.1f} drugs/sec"
                print(f"Progress: {params}")
                
                # Update progress file
                with open(progress_file, 'w') as f:
                    f.write(f"{params}\n")
            
            # Save batch every 50 items
            if len(batch_results) >= 50:
                with write_lock:
                    pd.DataFrame(batch_results).to_csv(output_file, mode='a', header=False, index=False)
                batch_results = []
        
        # Save remaining
        if batch_results:
            with write_lock:
                pd.DataFrame(batch_results).to_csv(output_file, mode='a', header=False, index=False)

    with open(progress_file, 'w') as f:
        f.write(f"DONE\n")
        
    print("🎉 Structure fetching complete!")

if __name__ == "__main__":
    fetch_drug_structures()
