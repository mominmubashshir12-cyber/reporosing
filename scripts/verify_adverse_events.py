import sys
import os
sys.path.append(os.getcwd())
from model.adverse_events import get_ae_model

def verify_ae_model():
    print("🏥 Initializing Adverse Event Model...")
    try:
        model = get_ae_model()
    except Exception as e:
        print(f"❌ Failed to initialize model: {e}")
        return

    test_drugs = ["Metformin", "Atorvastatin", "UnknownDrug"]
    
    print("\n🧪 Running Predictions:")
    for drug in test_drugs:
        print(f"\nDrug: {drug}")
        try:
            results = model.predict_adverse_events(drug)
            print(f"  Risk Level: {results['risk_level']}")
            print(f"  Risk Score: {results['risk_score']}")
            print(f"  Common SE: {', '.join(results['common'])}")
            print("  ✅ Prediction successful")
        except Exception as e:
            print(f"  ❌ Prediction failed: {e}")

if __name__ == "__main__":
    verify_ae_model()
