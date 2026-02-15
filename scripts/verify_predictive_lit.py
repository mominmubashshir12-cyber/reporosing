import sys
import os
sys.path.append(os.getcwd())
from model.literature import get_literature_model

def verify_predictive_lit():
    print("🔮 Initializing Predictive Literature Model...")
    model = get_literature_model()
    
    # Mock Data
    mock_findings = ["in vitro inhibition of cancer cell growth", "downregulation of inflammatory markers"]
    mock_limitations = ["small sample size", "lack of mechanistic data"]
    mock_goals = ["investigate the anti-inflammatory properties"]
    
    print(f"\n🧠 Testing Future Scope Prediction...")
    predictions = model._predict_future_scope(mock_findings, mock_limitations)
    for p in predictions:
        print(f"  ✨ {p}")
        
    # Check logic
    if not any("animal models" in p for p in predictions):
        print("❌ Failed to predict 'in vivo' from 'in vitro'")
    if not any("Large-scale" in p for p in predictions):
        print("❌ Failed to predict 'Large-scale' from 'small sample'")
        
    print(f"\n🚀 Testing Research Catalyst...")
    catalyst = model._generate_catalyst(mock_findings, mock_goals)
    print(f"  🔥 {catalyst}")
    
    if "Hypothesis" in catalyst:
        print("\n✅ Predictive Analysis Verification Passed!")
    else:
        print("\n❌ Catalyst generation failed")

if __name__ == "__main__":
    verify_predictive_lit()
