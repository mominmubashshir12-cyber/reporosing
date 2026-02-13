import pandas as pd
import os

# Define paths
base_dir = r"c:\Users\USER\drug_repurposing_ai\data"
input_file = os.path.join(base_dir, 'repodb.csv')
output_file = os.path.join(base_dir, 'repodb_clean.csv')

# Handle potential filename discrepancy
if not os.path.exists(input_file):
    alt_file = os.path.join(base_dir, 'repodb.csv.csv')
    if os.path.exists(alt_file):
        print(f"Note: Using {alt_file} instead of {input_file}")
        input_file = alt_file
    elif os.path.exists(os.path.join(base_dir, 'full.csv')):
         input_file = os.path.join(base_dir, 'full.csv')
         print(f"Note: Using {input_file}")

# Load RepoDB
if os.path.exists(input_file):
    repodb = pd.read_csv(input_file)
    print("Original shape:", repodb.shape)
    print(repodb.head())
    print(repodb['status'].value_counts())

    # Keep only Approved and Withdrawn (our positive and negative labels)
    filtered = repodb[repodb['status'].isin(['Approved', 'Withdrawn'])].copy()

    # Create binary label
    filtered['label'] = filtered['status'].apply(
        lambda x: 1 if x == 'Approved' else 0
    )

    print("\nFiltered shape:", filtered.shape)
    print("Label distribution:\n", filtered['label'].value_counts())

    # Save cleaned data
    filtered.to_csv(output_file, index=False)
    print("\nCleaned data saved!")
else:
    print(f"Error: Could not find input file at {input_file}")
