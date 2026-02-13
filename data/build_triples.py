import pandas as pd
import os

# Robust path handling
base_dir = os.path.dirname(os.path.abspath(__file__))
input_file = os.path.join(base_dir, 'repodb_clean.csv')
output_file = os.path.join(base_dir, 'drug_disease_triples.tsv')

if not os.path.exists(input_file):
    print(f"Error: {input_file} not found.")
    exit(1)

print(f"Loading data from {input_file}...")
repodb = pd.read_csv(input_file)

triples = []

# Add drug-disease triples
for _, row in repodb.iterrows():
    drug = str(row['drug_name']).strip()
    disease = str(row['ind_name']).strip()
    status = row['status']
    
    if status == 'Approved':
        relation = 'treats'
    else:
        # Assuming filtered dataset contains 'Withdrawn' as the other status
        relation = 'failed_for'
    
    triples.append((drug, relation, disease))

# Create DataFrame
triples_df = pd.DataFrame(triples, columns=['head', 'relation', 'tail'])

# Remove duplicates
triples_df = triples_df.drop_duplicates()

print(f"Total triples: {len(triples_df)}")
print(f"Unique drugs: {triples_df['head'].nunique()}")
print(f"Unique diseases: {triples_df['tail'].nunique()}")
print(f"Relations: {triples_df['relation'].unique()}")
print("\nSample triples:")
print(triples_df.head(10))

# Save as TSV (tab-separated, required by PyKEEN)
triples_df.to_csv(output_file, sep='\t', index=False, header=False)
print(f"\nTriples file saved to {output_file}!")
