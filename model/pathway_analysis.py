import re
import pandas as pd
import networkx as nx
from typing import Dict, List, Any

class PathwayAnalysisModel:
    def __init__(self):
        # Static fallback for well-known drugs
        self._static_db = {
            'Metformin': {
                'AMPK Signaling Pathway': ['PRKAA1', 'PRKAA2', 'MTOR'],
                'Insulin Signaling Pathway': ['INSR', 'IRS1', 'PIK3CA'],
                'Longevity Regulating Pathway': ['SIRT1', 'FOXO3']
            },
            'Aspirin': {
                'Arachidonic Acid Metabolism': ['PTGS1', 'PTGS2'],
                'Platelet Activation': ['TBXA2R', 'P2RY12'],
                'NF-kappa B Signaling Pathway': ['NFKB1', 'RELA']
            },
            'Atorvastatin': {
                'Cholesterol Metabolism': ['HMGCR', 'LDLR'],
                'PPAR Signaling Pathway': ['PPARA', 'PPARG'],
                'Atherosclerosis Pathway': ['NOS3']
            },
            'Sildenafil': {
                'cGMP-PKG Signaling Pathway': ['PDE5A', 'PRKG1'],
                'Vascular Smooth Muscle Contraction': ['MYLK', 'ROCK1'],
                'Calcium Signaling Pathway': ['PLCB1', 'ITPR1']
            }
        }

    def get_pathways(self, drug_name: str) -> Dict[str, List[str]]:
        """Get biological pathways for a drug — static fallback first, then live web search."""
        # Return static if available
        if drug_name in self._static_db:
            return self._static_db[drug_name]

        # Dynamic web search for any other drug
        return self._search_pathways_web(drug_name)

    def _search_pathways_web(self, drug_name: str) -> Dict[str, List[str]]:
        """Search for drug pathways via DuckDuckGo and extract gene/pathway names."""
        try:
            from duckduckgo_search import DDGS
            ddgs = DDGS()
            results = ddgs.text(
                f"{drug_name} biological pathway mechanism KEGG Reactome gene target",
                max_results=10
            )

            if not results:
                return {}

            text_blob = " ".join([r.get('body', '') + " " + r.get('title', '') for r in results])

            # Extract pathway-like phrases (e.g., "MAPK signaling pathway", "PI3K/AKT pathway")
            pathway_patterns = re.findall(
                r'([A-Z][A-Za-z0-9/\-]+ (?:signaling |biosynthesis |metabolism |regulation |)?pathway)',
                text_blob
            )

            # Extract gene-like tokens (ALL_CAPS 2-6 chars)
            stopwords = {'THE', 'AND', 'FOR', 'FDA', 'NHS', 'WHO', 'USA', 'DNA', 'RNA',
                         'NOT', 'USE', 'MAY', 'CAN', 'BUT', 'DRUG', 'WITH', 'FROM',
                         'THIS', 'ALSO', 'BEEN', 'HAVE', 'MORE', 'SOME', 'USED'}
            gene_tokens = re.findall(r'\b[A-Z][A-Z0-9\-]{1,5}\b', text_blob)
            genes = list(dict.fromkeys(
                g for g in gene_tokens if g not in stopwords and g.upper() != drug_name.upper()
            ))[:12]

            # Build pathway → genes mapping
            pathways = {}
            unique_pathways = list(dict.fromkeys(pathway_patterns))[:4]

            if unique_pathways and genes:
                chunk = max(1, len(genes) // max(1, len(unique_pathways)))
                for i, pw in enumerate(unique_pathways):
                    assigned = genes[i * chunk: i * chunk + chunk] or genes[:2]
                    pathways[pw] = assigned
            elif genes:
                # No pathway names found — group genes under a generic label
                pathways[f"{drug_name} Mechanism of Action"] = genes[:6]

            return pathways

        except Exception:
            return {}

    def get_pathway_network(self, drug_name: str) -> Dict[str, Any]:
        """Generate node/edge data for Pyvis network visualization."""
        pathways = self.get_pathways(drug_name)

        nodes = []
        edges = []

        # Central drug node
        nodes.append({'id': drug_name, 'label': drug_name, 'group': 'drug', 'value': 20})

        for pathway, genes in pathways.items():
            nodes.append({'id': pathway, 'label': pathway, 'group': 'pathway', 'value': 15})
            edges.append({'from': drug_name, 'to': pathway, 'label': 'affects'})

            for gene in genes:
                nodes.append({'id': gene, 'label': gene, 'group': 'gene', 'value': 10})
                edges.append({'from': pathway, 'to': gene, 'label': 'involves'})

        return {'nodes': nodes, 'edges': edges}


_pathway_model = PathwayAnalysisModel()

import streamlit as st

@st.cache_resource
def get_pathway_model():
    return _pathway_model
