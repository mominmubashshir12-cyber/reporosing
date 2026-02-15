import sys
import os
import pandas as pd
import numpy as np

# CRITICAL FIXES FOR TORCH/WINDOWS HANGS
os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"

sys.path.append(os.getcwd())
from model.custom_ml import get_ml_pipeline

def verify_ml_pipeline():
    print("🤖 Initializing Custom ML Pipeline...")
    pipeline = get_ml_pipeline()
    
    # 1. Create Dummy Data
    print("\n📊 Creating dummy dataset...")
    df = pd.DataFrame({
        'feature1': np.random.normal(0, 1, 100),
        'feature2': np.random.normal(5, 2, 100),
        'category': np.random.choice(['A', 'B'], 100),
        'target': np.random.randint(0, 2, 100)
    })
    
    # 2. Train Model
    print("\n🧠 Training Random Forest...")
    result = pipeline.train(df, 'target', 'Random Forest', {'n_estimators': 10})
    
    if result['status'] == 'success':
        print("  ✅ Training Successful")
        print(f"  Metrics: {result['metrics']}")
    else:
        print(f"  ❌ Training Failed: {result.get('error')}")
        return

    # 3. Save/Load
    print("\n💾 Testing Model Persistence...")
    save_path = "temp_model.pkl"
    if pipeline.save_model(save_path):
        print("  ✅ Model Saved")
        
        loaded = pipeline.load_model(save_path)
        if loaded:
             print("  ✅ Model Loaded back successfully")
        else:
             print("  ❌ Failed to load model")
             
        # Cleanup
        if os.path.exists(save_path):
            os.remove(save_path)
    else:
        print("  ❌ Failed to save model")

if __name__ == "__main__":
    verify_ml_pipeline()
