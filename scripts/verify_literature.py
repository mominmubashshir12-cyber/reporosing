import sys
import os

# CRITICAL FIXES FOR TORCH/WINDOWS HANGS
os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"

sys.path.append(os.getcwd())
from model.literature import get_literature_model

def verify_literature():
    print("📚 Initializing Literature Model...")
    model = get_literature_model()
    
    query = "Metformin AND Diabetes"
    print(f"\n🔍 Searching PubMed for: {query}")
    
    try:
        papers, error = model.search_pubmed(query, max_results=3)
        
        if error:
            print(f"❌ Error: {error}")
            return
            
        print(f"✅ Found {len(papers)} papers")
        
        for p in papers:
            print(f"\n📄 {p['title']}")
            print(f"   Authors: {p['authors_str']}")
            print(f"   PMID: {p['pmid']}")
            if p['abstract']:
                print("   ✅ Abstract found")
                # Test Summarization
                summary = model.summarize_abstract(p['abstract'], num_sentences=1)
                print(f"   📝 Summary: {summary[:100]}...")
            else:
                print("   ⚠️ No Abstract")
                
    except Exception as e:
        print(f"❌ Verification failed: {e}")

if __name__ == "__main__":
    verify_literature()
