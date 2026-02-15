import sys
import os

# CRITICAL FIXES FOR TORCH/WINDOWS HANGS
os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"

sys.path.append(os.getcwd())
from model.pathway_analysis import get_pathway_model

def verify_pathway_model():
    print("🧬 Initializing Pathway Analysis Model...")
    try:
        model = get_pathway_model()
    except Exception as e:
        print(f"❌ Failed to initialize model: {e}")
        return

    test_drug = "Metformin"
    print(f"\n🧪 Testing Pathway Analysis for {test_drug}:")
    
    try:
        # 1. Get raw pathways
        pathways = model.get_pathways(test_drug)
        if pathways:
            print(f"  ✅ Found {len(pathways)} pathways.")
            for p, genes in pathways.items():
                print(f"    - {p}: {len(genes)} genes")
        else:
            print("  ❌ No pathways found.")
            
        # 2. Get network graph
        graph = model.get_pathway_network(test_drug)
        if graph['nodes'] and graph['edges']:
            print(f"  ✅ Network Generated: {len(graph['nodes'])} nodes, {len(graph['edges'])} edges")
        else:
            print("  ❌ Network generation failed.")
            
    except Exception as e:
        print(f"  ❌ Analysis failed: {e}")

if __name__ == "__main__":
    verify_pathway_model()
