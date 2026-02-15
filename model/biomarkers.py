import pandas as pd
import numpy as np
from typing import Dict, List, Any

class BiomarkerModel:
    def __init__(self):
        # Simulated gene expression data for diseases
        self.disease_genes = {
            'Diabetes': {
                'up_regulated': ['IRS1', 'PDK4', 'FOXO1', 'PGC1A'],
                'down_regulated': ['GLUT4', 'AMPK', 'MTOR', 'RPS6']
            },
            'Alzheimer\'s': {
                'up_regulated': ['APP', 'PSEN1', 'MAPT', 'BACE1'],
                'down_regulated': ['BDNF', 'SYN1', 'DLG4', 'ACHE']
            },
            'Cancer': {
                'up_regulated': ['TP53', 'MYC', 'RAS', 'EGFR'],
                'down_regulated': ['PTEN', 'RB1', 'BRCA1', 'BRCA2']
            }
        }
    
    def get_gene_expression_data(self, disease: str) -> pd.DataFrame:
        """
        Generate simulated differential gene expression data (Volcano Plot).
        Returns DataFrame with [Gene, log2FoldChange, p_value, neg_log10_p].
        """
        np.random.seed(42)
        n_genes = 1000
        
        # Base random data
        genes = [f"GENE_{i}" for i in range(n_genes)]
        log2fc = np.random.normal(0, 1, n_genes)
        p_values = np.random.uniform(0, 1, n_genes)
        
        # Inject disease-specific signal if known
        known_up = []
        known_down = []
        
        if disease in self.disease_genes:
            known_up = self.disease_genes[disease]['up_regulated']
            known_down = self.disease_genes[disease]['down_regulated'] 
        elif "diabetes" in disease.lower():
            known_up = self.disease_genes['Diabetes']['up_regulated']
            known_down = self.disease_genes['Diabetes']['down_regulated']

        # Add simulated signals
        if known_up:
            for i, gene in enumerate(known_up):
                genes[i] = gene
                log2fc[i] = np.random.normal(2.5, 0.5) # Strongly Up
                p_values[i] = np.random.uniform(1e-10, 1e-5)
                
        if known_down:
            for i, gene in enumerate(known_down):
                idx = i + len(known_up)
                genes[idx] = gene
                log2fc[idx] = np.random.normal(-2.5, 0.5) # Strongly Down
                p_values[idx] = np.random.uniform(1e-10, 1e-5)
                
        # Calculate -log10 p-value
        neg_log10_p = -np.log10(p_values)
        
        df = pd.DataFrame({
            'Gene': genes,
            'log2FoldChange': log2fc, # Keep as float
            'p_value': p_values,      # Keep as float
            'neg_log10_p': neg_log10_p # Keep as float
        })
        
        # Define significance for plotting
        conditions = [
            (df['log2FoldChange'] > 1) & (df['neg_log10_p'] > 1.3),
            (df['log2FoldChange'] < -1) & (df['neg_log10_p'] > 1.3)
        ]
        choices = ['Up', 'Down']
        df['Significance'] = np.select(conditions, choices, default='NS')
        
        return df

    def analyze_drug_reversal(self, drug: str, disease: str) -> Dict[str, Any]:
        """
        Analyze if a drug reverses the disease gene signature.
        """
        df = self.get_gene_expression_data(disease)
        
        # Identify top disease markers
        # Ensure log2FoldChange is sorted correctly
        up_markers = df[df['Significance'] == 'Up'].nlargest(5, 'log2FoldChange')['Gene'].tolist()
        down_markers = df[df['Significance'] == 'Down'].nsmallest(5, 'log2FoldChange')['Gene'].tolist()
        
        # Simulate drug effect (reversal)
        # In reality, this would utilize LINCS L1000 signatures
        reversal_score = np.random.uniform(0.3, 0.9) 
        
        reversed_genes = []
        status = "Minimal Reversal"
        color = "error"
        
        if reversal_score > 0.5:
            # Simulate success
            reversed_genes = up_markers[:2] + down_markers[:2]
            status = "Significant Reversal"
            color = "success"
            
        return {
            'reversal_score': reversal_score,
            'status': status,
            'color': color,
            'disease_up_genes': up_markers,
            'disease_down_genes': down_markers,
            'reversed_genes': reversed_genes
        }

_biomarker_model = BiomarkerModel()

import streamlit as st

@st.cache_resource
def get_biomarker_model():
    return _biomarker_model
