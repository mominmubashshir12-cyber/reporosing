import sys
import os
sys.path.append(os.getcwd())
from model.literature import get_literature_model

def verify_advanced_literature():
    print("🔬 Initializing Advanced Literature Model...")
    model = get_literature_model()
    
    # Mock Abstract with all categories
    mock_abstract = """
    We aimed to investigate the effect of Metformin on cancer cells. 
    The results show that Metformin significantly inhibits cell growth.
    However, a limitation of this study is the small sample size.
    Future studies are needed to validate these findings in larger cohorts.
    """
    
    print(f"\n📄 Analyzing Mock Abstract...")
    analysis = model.analyze_paper(mock_abstract)
    
    print(f"\n📊 Extraction Results:")
    print(f"  🎯 Goals: {analysis['goals']}")
    print(f"  🔎 Findings: {analysis['findings']}")
    print(f"  ⚠️ Limitations: {analysis['limitations']}")
    print(f"  🔮 Future Scope: {analysis['future_scope']}")
    print(f"  🦄 Uniqueness: {analysis['uniqueness']}")
    print(f"  🚀 Strategy: {analysis['strategy']}")
    
    # Assertions
    if not analysis['goals']: print("❌ Failed to extract Goals")
    if not analysis['findings']: print("❌ Failed to extract Findings")
    if not analysis['limitations']: print("❌ Failed to extract Limitations")
    if not analysis['future_scope']: print("❌ Failed to extract Future Scope")
    
    if all(analysis.values()):
        print("\n✅ Advanced Analysis Verification Passed!")

if __name__ == "__main__":
    verify_advanced_literature()
