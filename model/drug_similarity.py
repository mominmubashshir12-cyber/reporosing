import sys
import os
from config import logger
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import DATA_DIR, COL_DRUG_NAME, COL_SMILES
import pandas as pd
import numpy as np
import pickle
from pathlib import Path
from typing import List, Dict, Tuple, Optional
from rdkit import Chem
from rdkit.Chem import AllChem, DataStructs, Draw
from rdkit import RDLogger
import base64
from io import BytesIO

# Suppress RDKit warnings
RDLogger.DisableLog('rdApp.*')

class DrugSimilarityModel:
    def __init__(self):
        self.base_dir = Path(__file__).parent.parent
        self.data_path = self.base_dir / 'data' / 'drug_structures.csv'
        self.cache_path = self.base_dir / 'data' / 'drug_fingerprints.pkl'
        self.df = None
        self.fingerprints = None
        self.indices = None
        
    def load_data(self):
        """Load drug data and fingerprints (cached if available)."""
        if not self.data_path.exists():
            logger.info("⚠️ Drug structure data not found. Please run fetch_structures.py first.")
            return False

        # Load CSV
        self.df = pd.concat((chunk for chunk in pd.read_csv(self.data_path, dtype={COL_DRUG_NAME: 'category', COL_SMILES: 'string'}, chunksize=10000)), ignore_index=True)
        # Filter out invalid SMILES
        self.df = self.df.dropna(subset=[COL_SMILES])
        
        # Try loading cached fingerprints
        if self.cache_path.exists():
            try:
                with open(self.cache_path, 'rb') as f:
                    cache_data = pickle.load(f)
                    self.fingerprints = cache_data['fingerprints']
                    self.indices = cache_data['indices']
                logger.info(f"✅ Loaded {len(self.fingerprints)} fingerprints from cache")
                return True
            except Exception as e:
                logger.info(f"⚠️ Failed to load cache: {e}")
        
        # Recompute if cache missing or failed
        self.compute_fingerprints()
        return True

    def compute_fingerprints(self):
        """Generate Morgan fingerprints for all drugs."""
        logger.info("🧪 Computing fingerprints...")
        fingerprints = []
        indices = []
        
        for idx, row in self.df.iterrows():
            smiles = row['smiles']
            try:
                mol = Chem.MolFromSmiles(smiles)
                if mol:
                    # Radius 2 is roughly equivalent to ECFP4
                    fp = AllChem.GetMorganFingerprintAsBitVect(mol, 2, nBits=2048)
                    fingerprints.append(fp)
                    indices.append(idx)
            except Exception:
                continue
                
        self.fingerprints = fingerprints
        self.indices = indices
        
        # Save cache
        with open(self.cache_path, 'wb') as f:
            pickle.dump({
                'fingerprints': fingerprints,
                'indices': indices
            }, f)
        logger.info(f"💾 Cached {len(fingerprints)} fingerprints")

    def find_similar(self, query_smiles: str, top_k: int = 5) -> List[Dict]:
        """Find similar drugs for a given SMILES string."""
        if not self.fingerprints:
            if not self.load_data():
                return []
                
        # Generate query fingerprint
        try:
            mol = Chem.MolFromSmiles(query_smiles)
            if not mol:
                return []
            query_fp = AllChem.GetMorganFingerprintAsBitVect(mol, 2, nBits=2048)
        except Exception:
            return []
            
        # Calculate similarities
        scores = DataStructs.BulkTanimotoSimilarity(query_fp, self.fingerprints)
        
        # Get top K results
        # Use numpy argsort for efficiency if list is large, but list is small (<2000)
        scored_results = []
        for i, score in enumerate(scores):
            idx = self.indices[i]
            drug_data = self.df.loc[idx]
            scored_results.append({
                'drug_name': drug_data['drug_name'],
                'smiles': drug_data['smiles'],
                'similarity': score,
                'formula': drug_data.get('formula', ''),
                'mw': drug_data.get('molecular_weight', '')
            })
            
        # Sort by similarity desc
        scored_results.sort(key=lambda x: x['similarity'], reverse=True)
        
        # Filter out exact identity (score 1.0) if it's the same drug name? 
        # Usually users want to see the drug itself too, or maybe not. 
        # Let's keep it but maybe users can filter.
        
        return scored_results[:top_k]

    def get_mol_image(self, smiles: str) -> Optional[str]:
        """Generate base64 image of molecule."""
        try:
            mol = Chem.MolFromSmiles(smiles)
            if not mol:
                return None
            img = Draw.MolToImage(mol, size=(300, 300))
            buffered = BytesIO()
            img.save(buffered, format="PNG")
            img_str = base64.b64encode(buffered.getvalue()).decode()
            return f"data:image/png;base64,{img_str}"
        except Exception:
            return None

    def resolve_drug_name(self, query: str) -> Tuple[Optional[str], Optional[str]]:
        """
        Resolve a drug name to its canonical name and SMILES using fuzzy matching.
        Returns: (Canonical Name, SMILES) or (None, None)
        """
        if self.df is None:
            if not self.load_data():
                return None, None
        
        query = query.strip().lower()
        
        # 1. Exact match (case-insensitive)
        exact = self.df[self.df['drug_name'].str.lower() == query]
        if not exact.empty:
            return exact.iloc[0]['drug_name'], exact.iloc[0]['smiles']
            
        # 2. Starts with match
        starts = self.df[self.df['drug_name'].str.lower().str.startswith(query)]
        if not starts.empty:
            # Return the shortest match (likely the base drug)
            best_match = starts.loc[starts['drug_name'].str.len().idxmin()]
            return best_match['drug_name'], best_match['smiles']
            
        # 3. Contains match
        contains = self.df[self.df['drug_name'].str.lower().str.contains(query, regex=False)]
        if not contains.empty:
            # Return the shortest match
            best_match = contains.loc[contains['drug_name'].str.len().idxmin()]
            return best_match['drug_name'], best_match['smiles']
            
        return None, None

# Global instance
_similarity_model = None

import streamlit as st

@st.cache_resource
def get_similarity_model():
    global _similarity_model
    if _similarity_model is None:
        _similarity_model = DrugSimilarityModel()
        _similarity_model.load_data()
    return _similarity_model
