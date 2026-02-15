import pandas as pd
import numpy as np
from typing import Dict, List, Any, Tuple

class TargetAnalysisModel:
    def __init__(self):
        # Simulated Drug-Target Database (DrugBank / UniProt style)
        self.drug_targets = {
            'Metformin': [
                {'gene': 'PRKAA1', 'name': 'AMP-activated protein kinase alpha 1', 'type': 'Protein', 'action': 'Activator'},
                {'gene': 'PRKAA2', 'name': 'AMP-activated protein kinase alpha 2', 'type': 'Protein', 'action': 'Activator'},
                {'gene': 'GPD1', 'name': 'Glycerol-3-phosphate dehydrogenase [NAD(+)]', 'type': 'Enzyme', 'action': 'Inhibitor'}
            ],
            'Aspirin': [
                {'gene': 'PTGS1', 'name': 'Prostaglandin G/H synthase 1', 'type': 'Enzyme', 'action': 'Inhibitor'},
                {'gene': 'PTGS2', 'name': 'Prostaglandin G/H synthase 2', 'type': 'Enzyme', 'action': 'Inhibitor'}
            ],
            'Atorvastatin': [
                {'gene': 'HMGCR', 'name': '3-hydroxy-3-methylglutaryl-coenzyme A reductase', 'type': 'Enzyme', 'action': 'Inhibitor'}
            ],
            'Sildenafil': [
                {'gene': 'PDE5A', 'name': 'cGMP-specific 3\',5\'-cyclic phosphodiesterase', 'type': 'Enzyme', 'action': 'Inhibitor'}
            ]
        }
        
        # Simulated Druggability Scores
        self.target_scores = {
            'PRKAA1': 0.85, 'PRKAA2': 0.82, 'GPD1': 0.75,
            'PTGS1': 0.95, 'PTGS2': 0.92,
            'HMGCR': 0.98,
            'PDE5A': 0.94
        }
    
    def get_targets(self, drug_name: str) -> List[Dict]:
        """Get known targets for a drug."""
        return self.drug_targets.get(drug_name, [])

    def get_target_network(self, drug_name: str) -> Dict[str, Any]:
        """Generate graph data for Drug-Target-Disease interactions."""
        targets = self.get_targets(drug_name)
        if not targets:
            return {'nodes': [], 'edges': []}
            
        nodes = []
        edges = []
        
        # Drug Node
        nodes.append({'id': drug_name, 'label': drug_name, 'group': 'drug', 'value': 25})
        
        for t in targets:
            gene = t['gene']
            # Target Node
            nodes.append({'id': gene, 'label': gene, 'group': 'target', 'title': t['name'], 'value': 15})
            edges.append({'from': drug_name, 'to': gene, 'label': t['action']})
            
            # Simulated downstream effects / disease links
            score = self.target_scores.get(gene, 0.5)
            if score > 0.8:
                effect_node = f"Modulates {gene} Pathway"
                nodes.append({'id': effect_node, 'label': "Disease Modulation", 'group': 'effect', 'value': 10})
                edges.append({'from': gene, 'to': effect_node, 'label': 'effect'})
                
        return {'nodes': nodes, 'edges': edges}

    def assess_druggability(self, gene_name: str) -> float:
        """Return a druggability score (0-1) for a gene target."""
        return self.target_scores.get(gene_name, np.random.uniform(0.4, 0.7))

_target_model = TargetAnalysisModel()

import streamlit as st

@st.cache_resource
def get_target_model():
    return _target_model
