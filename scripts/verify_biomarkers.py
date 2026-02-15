import sys
import os
sys.path.append(os.getcwd())
from model.biomarkers import get_biomarker_model

def verify_biomarkers():
    print("🧬 Initializing Biomarker Model...")
    model = get_biomarker_model()
    
    disease = "Diabetes"
    print(f"\n📊 Generating Volcanco Data for {disease}...")
    
    try:
        df = model.get_gene_expression_data(disease)
        print(f"  ✅ Generated {len(df)} genes")
        print(f"  ✅ Columns: {list(df.columns)}")
        
        up_genes = df[df['Significance'] == 'Up']
        down_genes = df[df['Significance'] == 'Down']
        print(f"  ✅ Up-regulated: {len(up_genes)}")
        print(f"  ✅ Down-regulated: {len(down_genes)}")
        
        # Test Reversal
        drug = "Metformin"
        print(f"\n💊 Testing Drug Reversal for {drug}...")
        result = model.analyze_drug_reversal(drug, disease)
        
        print(f"  ✅ Score: {result['reversal_score']:.2f}")
        print(f"  ✅ Status: {result['status']}")
        print(f"  ✅ Reversed Genes: {result['reversed_genes']}")
        
    except Exception as e:
        print(f"❌ Verification failed: {e}")

if __name__ == "__main__":
    verify_biomarkers()
