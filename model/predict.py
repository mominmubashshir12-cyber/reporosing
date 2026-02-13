"""
Advanced Drug Repurposing Prediction Module
Provides comprehensive prediction capabilities using trained RotatE KGE model
"""

import torch
import pandas as pd
import numpy as np
import json
import os
from pathlib import Path
from typing import List, Tuple, Optional, Dict
from difflib import get_close_matches
import warnings

warnings.filterwarnings("ignore")


# ========== GLOBAL CACHE ==========
_MODEL = None
_ENTITY_TO_ID = None
_RELATION_TO_ID = None
_ID_TO_ENTITY = None
_REPODB_DATA = None
_ALL_DISEASES = None


# ========== HELPER FUNCTIONS ==========

def _get_base_dir() -> Path:
    """Get the project base directory."""
    return Path(__file__).parent.parent


def load_model() -> Tuple[object, Dict[str, int], Dict[str, int]]:
    """
    Load the trained model and mappings. Results are cached.
    
    Returns:
        Tuple of (model, entity_to_id, relation_to_id)
    
    Raises:
        FileNotFoundError: If model or mapping files don't exist
        Exception: If model loading fails
    """
    global _MODEL, _ENTITY_TO_ID, _RELATION_TO_ID, _ID_TO_ENTITY
    
    # Return cached if already loaded
    if _MODEL is not None:
        return _MODEL, _ENTITY_TO_ID, _RELATION_TO_ID
    
    print("📦 Loading model and mappings...")
    
    base_dir = _get_base_dir()
    model_dir = base_dir / 'model'
    
    # Load entity mappings
    entity_path = model_dir / 'entity_to_id.json'
    if not entity_path.exists():
        raise FileNotFoundError(f"Entity mappings not found: {entity_path}")
    
    with open(entity_path, 'r', encoding='utf-8') as f:
        _ENTITY_TO_ID = json.load(f)
    
    # Load relation mappings
    relation_path = model_dir / 'relation_to_id.json'
    if not relation_path.exists():
        raise FileNotFoundError(f"Relation mappings not found: {relation_path}")
    
    with open(relation_path, 'r', encoding='utf-8') as f:
        _RELATION_TO_ID = json.load(f)
    
    # Create reverse mapping
    _ID_TO_ENTITY = {v: k for k, v in _ENTITY_TO_ID.items()}
    
    # Load model
    model_path = model_dir / 'trained_model' / 'trained_model.pkl'
    if not model_path.exists():
        raise FileNotFoundError(f"Trained model not found: {model_path}")
    
    try:
        _MODEL = torch.load(str(model_path), map_location='cpu', weights_only=False)
        _MODEL.eval()
    except Exception as e:
        raise Exception(f"Failed to load model: {e}")
    
    print(f"✅ Loaded model with {len(_ENTITY_TO_ID)} entities, {len(_RELATION_TO_ID)} relations")
    
    return _MODEL, _ENTITY_TO_ID, _RELATION_TO_ID


def _load_repodb() -> pd.DataFrame:
    """Load RepoDB data for validation. Results are cached."""
    global _REPODB_DATA, _ALL_DISEASES
    
    if _REPODB_DATA is not None:
        return _REPODB_DATA
    
    base_dir = _get_base_dir()
    repodb_path = base_dir / 'data' / 'repodb_clean.csv'
    
    if not repodb_path.exists():
        raise FileNotFoundError(f"RepoDB data not found: {repodb_path}")
    
    _REPODB_DATA = pd.read_csv(repodb_path)
    _ALL_DISEASES = set(_REPODB_DATA['ind_name'].str.strip().tolist())
    
    return _REPODB_DATA


def _fuzzy_match_entity(name: str, entity_to_id: Dict[str, int], cutoff: float = 0.6) -> Optional[str]:
    """
    Find the closest matching entity name using fuzzy matching.
    
    Args:
        name: Entity name to match
        entity_to_id: Dictionary of valid entity names
        cutoff: Minimum similarity score (0-1)
    
    Returns:
        Best matching entity name or None if no good match
    """
    matches = get_close_matches(name, entity_to_id.keys(), n=1, cutoff=cutoff)
    return matches[0] if matches else None


# ========== MAIN PREDICTION FUNCTIONS ==========

def get_repurposing_candidates(
    drug_name: str,
    top_k: int = 10,
    use_fuzzy: bool = True
) -> Tuple[Optional[pd.DataFrame], Optional[str]]:
    """
    Get top drug repurposing candidates for a given drug.
    
    Args:
        drug_name: Name of the drug to analyze
        top_k: Number of top candidates to return
        use_fuzzy: If True, attempt fuzzy matching for drug name
    
    Returns:
        Tuple of (candidates_df, error_message)
        - candidates_df: DataFrame with columns [disease, raw_score, normalized_score, 
                         confidence, known_association]
        - error_message: Error string if failed, None if successful
    """
    try:
        # Load resources
        model, entity_to_id, relation_to_id = load_model()
        repodb = _load_repodb()
        
        # Check if drug exists (with fuzzy matching)
        original_drug_name = drug_name
        if drug_name not in entity_to_id:
            if use_fuzzy:
                matched = _fuzzy_match_entity(drug_name, entity_to_id)
                if matched:
                    drug_name = matched
                    print(f"ℹ️  Using fuzzy match: '{original_drug_name}' → '{drug_name}'")
                else:
                    return None, f"Drug '{original_drug_name}' not found in knowledge graph. No close matches."
            else:
                return None, f"Drug '{drug_name}' not found in knowledge graph"
        
        # Get IDs
        drug_id = entity_to_id[drug_name]
        relation_id = relation_to_id.get('treats', list(relation_to_id.values())[0])
        
        # Filter diseases that exist in both KG and RepoDB
        diseases = [e for e in entity_to_id.keys() if e in _ALL_DISEASES]
        disease_ids = [entity_to_id[d] for d in diseases]
        
        if not disease_ids:
            return None, "No candidate diseases found"
        
        # Create triples tensor
        triples = torch.zeros((len(disease_ids), 3), dtype=torch.long)
        triples[:, 0] = drug_id
        triples[:, 1] = relation_id
        triples[:, 2] = torch.tensor(disease_ids, dtype=torch.long)
        
        # Score
        with torch.no_grad():
            scores = model.score_hrt(triples).squeeze().cpu().numpy()
        
        # Handle single score
        if isinstance(scores, float) or scores.ndim == 0:
            scores = [float(scores)]
        
        # Create results dataframe
        results = pd.DataFrame({
            'disease': diseases,
            'raw_score': scores
        })
        
        # Sort by score and get top_k
        results = results.sort_values('raw_score', ascending=False).head(top_k).reset_index(drop=True)
        
        # Normalize scores (0-1 range)
        min_s, max_s = results['raw_score'].min(), results['raw_score'].max()
        if max_s != min_s:
            results['normalized_score'] = (results['raw_score'] - min_s) / (max_s - min_s)
        else:
            results['normalized_score'] = 1.0
        
        # Assign confidence levels
        def assign_confidence(score):
            if score > 0.7:
                return "High"
            elif score > 0.4:
                return "Medium"
            else:
                return "Low"
        
        results['confidence'] = results['normalized_score'].apply(assign_confidence)
        
        # Check if associations are known in RepoDB
        known_pairs = set(
            repodb[repodb['drug_name'] == drug_name]['ind_name'].str.strip().tolist()
        )
        results['known_association'] = results['disease'].isin(known_pairs)
        
        return results, None
        
    except Exception as e:
        return None, f"Prediction error: {str(e)}"


def get_drug_targets(drug_name: str) -> Tuple[Optional[List[str]], Optional[str]]:
    """
    Get gene/protein targets for a given drug.
    
    Args:
        drug_name: Name of the drug
    
    Returns:
        Tuple of (target_list, error_message)
        - target_list: List of gene/target names
        - error_message: Error string if failed, None if successful
    
    Note:
        This is a placeholder. In production, you'd integrate with DrugBank or similar.
    """
    try:
        # Load model to get entity mappings
        _, entity_to_id, relation_to_id = load_model()
        
        # Check if drug exists
        if drug_name not in entity_to_id:
            matched = _fuzzy_match_entity(drug_name, entity_to_id)
            if matched:
                drug_name = matched
            else:
                return None, f"Drug '{drug_name}' not found"
        
        # Placeholder: Return mock targets for demonstration
        # In production, query a real gene-drug database
        mock_targets = {
            'Metformin': ['AMPK', 'mTOR', 'GLUT4', 'IRS1', 'PDK1'],
            'Aspirin': ['COX1', 'COX2', 'PTGS1', 'PTGS2'],
            'Ibuprofen': ['COX1', 'COX2', 'PTGS1'],
        }
        
        targets = mock_targets.get(drug_name, [])
        
        if not targets:
            return [], None  # Empty list, no error
        
        return targets, None
        
    except Exception as e:
        return None, f"Error fetching targets: {str(e)}"


def get_disease_drugs(
    disease_name: str,
    top_k: int = 10,
    use_fuzzy: bool = True
) -> Tuple[Optional[pd.DataFrame], Optional[str]]:
    """
    Get top drug candidates for treating a given disease (reverse lookup).
    
    Args:
        disease_name: Name of the disease
        top_k: Number of top drug candidates to return
        use_fuzzy: If True, attempt fuzzy matching for disease name
    
    Returns:
        Tuple of (candidates_df, error_message)
        - candidates_df: DataFrame with columns [drug, raw_score, normalized_score, 
                         confidence, known_association]
        - error_message: Error string if failed, None if successful
    """
    try:
        # Load resources
        model, entity_to_id, relation_to_id = load_model()
        repodb = _load_repodb()
        
        # Check if disease exists (with fuzzy matching)
        original_disease_name = disease_name
        if disease_name not in entity_to_id:
            if use_fuzzy:
                matched = _fuzzy_match_entity(disease_name, entity_to_id)
                if matched:
                    disease_name = matched
                    print(f"ℹ️  Using fuzzy match: '{original_disease_name}' → '{disease_name}'")
                else:
                    return None, f"Disease '{original_disease_name}' not found. No close matches."
            else:
                return None, f"Disease '{disease_name}' not found"
        
        # Get IDs
        disease_id = entity_to_id[disease_name]
        relation_id = relation_to_id.get('treats', list(relation_to_id.values())[0])
        
        # Get all drugs from RepoDB
        all_drugs = repodb['drug_name'].unique().tolist()
        drug_entities = [d for d in all_drugs if d in entity_to_id]
        drug_ids = [entity_to_id[d] for d in drug_entities]
        
        if not drug_ids:
            return None, "No candidate drugs found"
        
        # Create triples tensor (drug, treats, disease)
        triples = torch.zeros((len(drug_ids), 3), dtype=torch.long)
        triples[:, 0] = torch.tensor(drug_ids, dtype=torch.long)
        triples[:, 1] = relation_id
        triples[:, 2] = disease_id
        
        # Score
        with torch.no_grad():
            scores = model.score_hrt(triples).squeeze().cpu().numpy()
        
        if isinstance(scores, float) or scores.ndim == 0:
            scores = [float(scores)]
        
        # Create results
        results = pd.DataFrame({
            'drug': drug_entities,
            'raw_score': scores
        })
        
        # Sort and get top_k
        results = results.sort_values('raw_score', ascending=False).head(top_k).reset_index(drop=True)
        
        # Normalize
        min_s, max_s = results['raw_score'].min(), results['raw_score'].max()
        if max_s != min_s:
            results['normalized_score'] = (results['raw_score'] - min_s) / (max_s - min_s)
        else:
            results['normalized_score'] = 1.0
        
        # Confidence
        results['confidence'] = results['normalized_score'].apply(
            lambda x: "High" if x > 0.7 else "Medium" if x > 0.4 else "Low"
        )
        
        # Known associations
        known_drugs = set(
            repodb[repodb['ind_name'] == disease_name]['drug_name'].tolist()
        )
        results['known_association'] = results['drug'].isin(known_drugs)
        
        return results, None
        
    except Exception as e:
        return None, f"Prediction error: {str(e)}"


def validate_with_repodb(drug_name: str, disease_name: str) -> Tuple[bool, str]:
    """
    Check if a drug-disease pair is a known association in RepoDB.
    
    Args:
        drug_name: Name of the drug
        disease_name: Name of the disease
    
    Returns:
        Tuple of (is_known, status_message)
        - is_known: True if association exists in RepoDB
        - status_message: Description of the association status
    """
    try:
        repodb = _load_repodb()
        
        # Check if pair exists
        match = repodb[
            (repodb['drug_name'].str.strip() == drug_name.strip()) &
            (repodb['ind_name'].str.strip() == disease_name.strip())
        ]
        
        if len(match) > 0:
            status = match.iloc[0]['label']
            if status == 1:
                return True, f"✅ Known association: {drug_name} is approved for {disease_name}"
            else:
                return True, f"⚠️  Failed/withdrawn: {drug_name} failed for {disease_name}"
        else:
            return False, f"ℹ️  Novel prediction: {drug_name} → {disease_name} not in RepoDB"
            
    except Exception as e:
        return False, f"Validation error: {str(e)}"


# ========== UTILITY FUNCTIONS ==========

def get_entity_list() -> List[str]:
    """Get list of all entities in the knowledge graph."""
    _, entity_to_id, _ = load_model()
    return sorted(entity_to_id.keys())


def get_drug_list() -> List[str]:
    """Get list of all drugs in RepoDB."""
    repodb = _load_repodb()
    return sorted(repodb['drug_name'].unique().tolist())


def get_disease_list() -> List[str]:
    """Get list of all diseases in RepoDB."""
    repodb = _load_repodb()
    return sorted(repodb['ind_name'].unique().tolist())


# ========== EXAMPLE USAGE ==========

if __name__ == "__main__":
    print("=" * 70)
    print("🧬 Drug Repurposing Prediction Module - Examples")
    print("=" * 70)
    print()
    
    # Example 1: Get repurposing candidates
    print("Example 1: Repurposing candidates for Metformin")
    print("-" * 70)
    candidates, error = get_repurposing_candidates("Metformin", top_k=5)
    if error:
        print(f"Error: {error}")
    else:
        print(candidates.to_string(index=False))
    print()
    
    # Example 2: Fuzzy matching
    print("Example 2: Fuzzy matching (typo: 'Asprin')")
    print("-" * 70)
    candidates, error = get_repurposing_candidates("Asprin", top_k=3, use_fuzzy=True)
    if error:
        print(f"Error: {error}")
    else:
        print(candidates.to_string(index=False))
    print()
    
    # Example 3: Reverse lookup
    print("Example 3: Drugs for 'Type 2 Diabetes'")
    print("-" * 70)
    drugs, error = get_disease_drugs("Type 2 Diabetes", top_k=5)
    if error:
        print(f"Error: {error}")
    else:
        print(drugs.to_string(index=False))
    print()
    
    # Example 4: Validation
    print("Example 4: Validate Metformin → Type 2 Diabetes")
    print("-" * 70)
    is_known, message = validate_with_repodb("Metformin", "Type 2 Diabetes")
    print(message)
    print()
    
    # Example 5: Drug targets
    print("Example 5: Get targets for Metformin")
    print("-" * 70)
    targets, error = get_drug_targets("Metformin")
    if error:
        print(f"Error: {error}")
    else:
        print(f"Targets: {', '.join(targets)}")
    print()
    
    print("=" * 70)
