import sys
import os
sys.path.append(os.getcwd())
from model.target_analysis import get_target_model

def verify_targets():
    print("🎯 Initializing Target Analysis Model...")
    model = get_target_model()
    
    drug = "Metformin"
    print(f"\n🔍 Analyzing Targets for {drug}...")
    
    try:
        targets = model.get_targets(drug)
        if not targets:
            print("❌ No targets found (Check mock data)")
            return
            
        print(f"✅ Found {len(targets)} targets")
        
        for t in targets:
            score = model.assess_druggability(t['gene'])
            print(f"  - 🧬 {t['gene']} ({t['type']}): {t['action']}")
            print(f"    ⭐ Druggability Score: {score:.2f}")
            
        # Test Network
        print("\n🕸️ Generating Network...")
        graph = model.get_target_network(drug)
        print(f"  ✅ Nodes: {len(graph['nodes'])}")
        print(f"  ✅ Edges: {len(graph['edges'])}")
        
    except Exception as e:
        print(f"❌ Verification failed: {e}")

if __name__ == "__main__":
    verify_targets()
