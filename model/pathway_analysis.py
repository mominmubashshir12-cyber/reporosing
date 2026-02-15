import pandas as pd
import networkx as nx
from typing import Dict, List, Any

class PathwayAnalysisModel:
    def __init__(self):
        # Simulated database of drug-pathway associations
        # In production, use APIs (KEGG, Reactome) or local databases
        self.pathway_db = {
            'Metformin': {
                'AMPK signaling pathway': ['PRKAA1', 'PRKAA2', 'MTOR'],
                'Insulin signaling pathway': ['INSR', 'IRS1', 'PIK3CA'],
                'Longevity regulating pathway': ['SIRT1', 'FOXO3']
            },
            'Aspirin': {
                'Arachidonic acid metabolism': ['PTGS1', 'PTGS2'],
                'Platelet activation': ['TBXA2R', 'P2RY12'],
                'NF-kappa B signaling pathway': ['NFKB1', 'RELA']
            },
            'Atorvastatin': {
                'Cholesterol metabolism': ['HMGCR', 'LDLR'],
                'PPAR signaling pathway': ['PPARA', 'PPARG'],
                'Fluid shear stress and atherosclerosis': ['NOS3']
            },
            'Sildenafil': {
                'cGMP-PKG signaling pathway': ['PDE5A', 'PRKG1'],
                'Vascular smooth muscle contraction': ['MYLK', 'ROCK1'],
                'Calcium signaling pathway': ['PLCB1', 'ITPR1']
            }
        }
        
    def get_pathways(self, drug_name: str) -> Dict[str, List[str]]:
        """Get pathways associated with a drug."""
        return self.pathway_db.get(drug_name, {})

    def get_pathway_network(self, drug_name: str) -> Dict[str, Any]:
        """Generate a NetworkX-compatible graph structure for visualization."""
        pathways = self.get_pathways(drug_name)
        
        nodes = []
        edges = []
        
        # Central node: Drug
        nodes.append({'id': drug_name, 'label': drug_name, 'group': 'drug', 'value': 20})
        
        for pathway, genes in pathways.items():
            # Pathway node
            nodes.append({'id': pathway, 'label': pathway, 'group': 'pathway', 'value': 15})
            edges.append({'from': drug_name, 'to': pathway, 'label': 'affects'})
            
            # Gene nodes
            for gene in genes:
                nodes.append({'id': gene, 'label': gene, 'group': 'gene', 'value': 10})
                edges.append({'from': pathway, 'to': gene, 'label': 'involves'})
                
        return {'nodes': nodes, 'edges': edges}

_pathway_model = PathwayAnalysisModel()

import streamlit as st

@st.cache_resource
def get_pathway_model():
    return _pathway_model
