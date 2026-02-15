import sys
import os
sys.path.append(os.getcwd())
from model.drug_combinations import get_combo_model

def verify_combo_model():
    print("⚗️ Initializing Drug Combination Model...")
    try:
        model = get_combo_model()
    except Exception as e:
        print(f"❌ Failed to initialize model: {e}")
        return

    test_cases = [
        ["Aspirin", "Warfarin"],
        ["Sildenafil", "Nitroglycerin"],
        ["Metformin", "Aspirin"],
    ]
    
    print("\n🧪 Testing Combinations:")
    for drugs in test_cases:
        print(f"\nAnalyzing: {drugs}")
        try:
            results = model.analyze_combination(drugs)
            print(f"  Alert: {results['safety_alert']}")
            if results['interactions']:
                for i in results['interactions']:
                    print(f"  ⚠️ Match: {i['pair']} - {i['severity']}")
            else:
                print("  ✅ No major interactions")
        except Exception as e:
            print(f"  ❌ Analysis failed: {e}")

if __name__ == "__main__":
    verify_combo_model()
