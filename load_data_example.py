import pandas as pd
import os

# Define the data directory
DATA_DIR = os.path.join(os.path.dirname(__file__), 'data')

def list_data_files():
    """Lists all CSV files in the data directory."""
    if not os.path.exists(DATA_DIR):
        print(f"Error: Data directory '{DATA_DIR}' not found.")
        return []
    
    files = [f for f in os.listdir(DATA_DIR) if f.endswith('.csv')]
    if not files:
        print(f"No CSV files found in '{DATA_DIR}'. Please add your data files there.")
    else:
        print(f"Found {len(files)} CSV file(s):")
        for f in files:
            print(f" - {f}")
    return files

def load_first_csv():
    """Loads the first CSV file found to demonstrate loading."""
    files = list_data_files()
    if files:
        first_file = files[0]
        file_path = os.path.join(DATA_DIR, first_file)
        try:
            df = pd.read_csv(file_path)
            print(f"\nSuccessfully loaded '{first_file}'!")
            print(f"Shape: {df.shape}")
            print("\nFirst 5 rows:")
            print(df.head())
        except Exception as e:
            print(f"Error loading '{first_file}': {e}")

if __name__ == "__main__":
    print("--- Data Loading Example ---")
    load_first_csv()
    print("\n--------------------------")
