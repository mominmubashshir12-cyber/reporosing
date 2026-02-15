"""
Advanced Drug Repurposing Prediction Module
Provides comprehensive prediction capabilities using trained RotatE KGE model
"""

# 🚨 CRITICAL: Fix PyTorch Windows threading issues
# MUST be set BEFORE importing torch
import os
os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"

import torch
import pandas as pd
import numpy as np
import json
import os
from pathlib import Path
from typing import List, Tuple, Optional, Dict
from difflib import get_close_matches
import warnings
from io import BytesIO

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


import streamlit as st

@st.cache_resource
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
    
    print("Loading model and mappings...")
    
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
    
    print(f"Loaded model with {len(_ENTITY_TO_ID)} entities, {len(_RELATION_TO_ID)} relations")
    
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
                if matched:
                    drug_name = matched
                    print(f"Using fuzzy match: '{original_drug_name}' -> '{drug_name}'")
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
                if matched:
                    disease_name = matched
                    print(f"Using fuzzy match: '{original_disease_name}' -> '{disease_name}'")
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
                return True, f"Known association: {drug_name} is approved for {disease_name}"
            else:
                return True, f"Failed/Withdrawn: {drug_name} failed for {disease_name}"
        else:
            return False, f"No known association found between '{drug_name}' and '{disease_name}'"
        
    except Exception as e:
        return False, f"Error validating: {str(e)}"


# ========== BATCH PROCESSING FUNCTIONS ==========

def batch_predict(
    drug_list: List[str],
    top_k: int = 10,
    progress_callback: Optional[callable] = None
) -> Tuple[Optional[pd.DataFrame], Optional[str]]:
    """
    Perform batch predictions for multiple drugs.
    
    Args:
        drug_list: List of drug names to predict for
        top_k: Number of disease candidates per drug
        progress_callback: Optional callback function(current, total) for progress updates
    
    Returns:
        Tuple of (all_results_df, error_message)
        - all_results_df: Combined DataFrame with 'drug' column added
        - error_message: Error string if failed, None if successful
    """
    try:
        all_results = []
        total_drugs = len(drug_list)
        
        for idx, drug in enumerate(drug_list):
            # Get predictions for this drug
            candidates, error = get_repurposing_candidates(drug, top_k)
            
            if not error and candidates is not None:
                # Add drug column
                candidates['drug'] = drug
                all_results.append(candidates)
            
            # Call progress callback if provided
            if progress_callback:
                progress_callback(idx + 1, total_drugs)
        
        if not all_results:
            return None, "No valid predictions generated for any drugs"
        
        # Combine all results
        combined_df = pd.concat(all_results, ignore_index=True)
        
        # Reorder columns to put drug first
        cols = ['drug'] + [col for col in combined_df.columns if col != 'drug']
        combined_df = combined_df[cols]
        
        return combined_df, None
        
    except Exception as e:
        return None, f"Batch prediction error: {str(e)}"


def compare_drugs(
    drugs: List[str],
    top_k: int = 10
) -> Tuple[Optional[Dict], Optional[str]]:
    """
    Compare predictions for multiple drugs to find common and unique diseases.
    
    Args:
        drugs: List of drug names to compare (2-5 recommended)
        top_k: Number of disease candidates per drug
    
    Returns:
        Tuple of (comparison_dict, error_message)
        comparison_dict contains:
        - 'results': Dict[drug_name -> DataFrame]
        - 'common_diseases': Set of diseases predicted for all drugs
        - 'unique_diseases': Dict[drug_name -> Set of unique diseases]
        - 'overlap_matrix': DataFrame showing disease overlap counts
    """
    try:
        if len(drugs) < 2:
            return None, "Need at least 2 drugs to compare"
        
        if len(drugs) > 5:
            return None, "Maximum 5 drugs can be compared at once"
        
        results = {}
        disease_sets = {}
        
        # Get predictions for each drug
        for drug in drugs:
            candidates, error = get_repurposing_candidates(drug, top_k)
            if error:
                return None, f"Error with drug '{drug}': {error}"
            
            results[drug] = candidates
            disease_sets[drug] = set(candidates['disease'].tolist())
        
        # Find common diseases (in all drugs)
        common_diseases = set.intersection(*disease_sets.values())
        
        # Find unique diseases for each drug
        unique_diseases = {}
        for drug, diseases in disease_sets.items():
            other_diseases = set()
            for other_drug, other_set in disease_sets.items():
                if other_drug != drug:
                    other_diseases.update(other_set)
            unique_diseases[drug] = diseases - other_diseases
        
        # Create overlap matrix
        overlap_matrix = pd.DataFrame(
            index=drugs,
            columns=drugs,
            dtype=int
        )
        for drug1 in drugs:
            for drug2 in drugs:
                overlap = len(disease_sets[drug1] & disease_sets[drug2])
                overlap_matrix.loc[drug1, drug2] = overlap
        
        comparison = {
            'results': results,
            'common_diseases': common_diseases,
            'unique_diseases': unique_diseases,
            'overlap_matrix': overlap_matrix,
            'disease_sets': disease_sets
        }
        
        return comparison, None
        
    except Exception as e:
        return None, f"Comparison error: {str(e)}"


def explain_prediction(
    drug: str,
    disease: str,
    score: float
) -> Tuple[Optional[Dict], Optional[str]]:
    """
    Explain why a drug-disease prediction has its confidence score.
    
    Args:
        drug: Drug name
        disease: Disease name
        score: The prediction score to explain
    
    Returns:
        Tuple of (explanation_dict, error_message)
        explanation_dict contains:
        - 'score_interpretation': What the score means
        - 'confidence_level': High/Medium/Low
        - 'similar_approved': List of similar approved drug-disease pairs
        - 'evidence_strength': Description of evidence
    """
    try:
        # Load model and validate
        model, entity_to_id, relation_to_id = load_model()
        repodb = _load_repodb()
        
        # Use fuzzy matching to find correct entity names
        matched_drug = _fuzzy_match_entity(drug, entity_to_id)
        matched_disease = _fuzzy_match_entity(disease, entity_to_id)
        
        # Check if entities exist
        if not matched_drug:
            return None, f"Drug '{drug}' not found in knowledge base"
        if not matched_disease:
            return None, f"Disease '{disease}' not found in knowledge base"
        
        # Use matched names for the rest of the function
        drug = matched_drug
        disease = matched_disease
        
        # Determine confidence level
        if score > 0.7:
            confidence_level = "High"
            interpretation = "Strong evidence for repurposing potential"
            color = "success"
        elif score > 0.4:
            confidence_level = "Medium"
            interpretation = "Moderate evidence, warrants further investigation"
            color = "warning"
        else:
            confidence_level = "Low"
            interpretation = "Weak evidence, exploratory stage only"
            color = "error"
        
        # Find similar approved drugs for this disease
        similar_approved = []
        disease_matches = repodb[
            (repodb['ind_name'] == disease) & 
            (repodb['label'] == 1)
        ]
        
        if len(disease_matches) > 0:
            similar_approved = disease_matches['drug_name'].head(3).tolist()
        
        # Calculate evidence factors
        evidence_factors = []
        
        # Factor 1: Known association check
        is_known = validate_with_repodb(drug, disease)[0]
        if is_known:
            evidence_factors.append("Known Approved Use (RepoDB)")
        else:
            evidence_factors.append("Novel Prediction (Not in RepoDB)")
        
        # Factor 2: Score strength
        if score > 0.8:
            evidence_factors.append("Very High Embedding Similarity")
        elif score > 0.6:
            evidence_factors.append("High Embedding Similarity")
        elif score > 0.4:
            evidence_factors.append("Moderate Embedding Similarity")
        else:
            evidence_factors.append("Low Embedding Similarity")
        
        # Factor 3: Similar drugs
        if similar_approved:
            evidence_factors.append(f"{len(similar_approved)} Similar Approved Drugs Found")
        else:
            evidence_factors.append("No Similar Approved Drugs in Database")
        
        explanation = {
            'score': score,
            'confidence_level': confidence_level,
            'score_interpretation': interpretation,
            'color': color,
            'similar_approved_drugs': similar_approved,
            'evidence_factors': evidence_factors,
            'recommendation': _get_recommendation(score, is_known)
        }
        
        return explanation, None
        
    except Exception as e:
        return None, f"Error generating explanation: {str(e)}"


def _get_recommendation(score: float, is_known: bool) -> str:
    """Get recommendation based on score and known status."""
    if is_known:
        return "This is a known approved use. Literature review recommended for latest findings."
    elif score > 0.7:
        return "Strong candidate for experimental validation and clinical trial design."
    elif score > 0.4:
        return "Moderate candidate. Consider mechanism-of-action analysis before trials."
    else:
        return "Weak signal. Additional computational validation recommended first."


def export_to_csv(df: pd.DataFrame) -> bytes:
    """Export DataFrame to CSV bytes for download."""
    return df.to_csv(index=False).encode('utf-8')


def export_to_excel(df: pd.DataFrame, sheet_name: str = "Predictions") -> bytes:
    """
    Export DataFrame to Excel bytes for download.
    
    Args:
        df: DataFrame to export
        sheet_name: Name of the Excel sheet
    
    Returns:
        Excel file as bytes
    """
    output = BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        df.to_excel(writer, sheet_name=sheet_name, index=False)
    return output.getvalue()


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


# ========== BATCH PROCESSING FUNCTIONS ==========

def batch_predict(
    drug_list: List[str],
    top_k: int = 10,
    progress_callback: Optional[callable] = None
) -> Tuple[Optional[pd.DataFrame], Optional[str]]:
    """
    Perform batch predictions for multiple drugs.
    
    Args:
        drug_list: List of drug names to predict for
        top_k: Number of disease candidates per drug
        progress_callback: Optional callback function(current, total) for progress updates
    
    Returns:
        Tuple of (all_results_df, error_message)
        - all_results_df: Combined DataFrame with 'drug' column added
        - error_message: Error string if failed, None if successful
    """
    try:
        all_results = []
        total_drugs = len(drug_list)
        
        for idx, drug in enumerate(drug_list):
            # Get predictions for this drug
            candidates, error = get_repurposing_candidates(drug, top_k)
            
            if not error and candidates is not None:
                # Add drug column
                candidates['drug'] = drug
                all_results.append(candidates)
            
            # Call progress callback if provided
            if progress_callback:
                progress_callback(idx + 1, total_drugs)
        
        if not all_results:
            return None, "No valid predictions generated for any drugs"
        
        # Combine all results
        combined_df = pd.concat(all_results, ignore_index=True)
        
        # Reorder columns to put drug first
        cols = ['drug'] + [col for col in combined_df.columns if col != 'drug']
        combined_df = combined_df[cols]
        
        return combined_df, None
        
    except Exception as e:
        return None, f"Batch prediction error: {str(e)}"


def compare_drugs(
    drugs: List[str],
    top_k: int = 10
) -> Tuple[Optional[Dict], Optional[str]]:
    """
    Compare predictions for multiple drugs to find common and unique diseases.
    
    Args:
        drugs: List of drug names to compare (2-5 recommended)
        top_k: Number of disease candidates per drug
    
    Returns:
        Tuple of (comparison_dict, error_message)
        comparison_dict contains:
        - 'results': Dict[drug_name -> DataFrame]
        - 'common_diseases': Set of diseases predicted for all drugs
        - 'unique_diseases': Dict[drug_name -> Set of unique diseases]
        - 'overlap_matrix': DataFrame showing disease overlap counts
    """
    try:
        if len(drugs) < 2:
            return None, "Need at least 2 drugs to compare"
        
        if len(drugs) > 5:
            return None, "Maximum 5 drugs can be compared at once"
        
        results = {}
        disease_sets = {}
        
        # Get predictions for each drug
        for drug in drugs:
            candidates, error = get_repurposing_candidates(drug, top_k)
            if error:
                return None, f"Error with drug '{drug}': {error}"
            
            results[drug] = candidates
            disease_sets[drug] = set(candidates['disease'].tolist())
        
        # Find common diseases (in all drugs)
        common_diseases = set.intersection(*disease_sets.values())
        
        # Find unique diseases for each drug
        unique_diseases = {}
        for drug, diseases in disease_sets.items():
            other_diseases = set()
            for other_drug, other_set in disease_sets.items():
                if other_drug != drug:
                    other_diseases.update(other_set)
            unique_diseases[drug] = diseases - other_diseases
        
        # Create overlap matrix
        overlap_matrix = pd.DataFrame(
            index=drugs,
            columns=drugs,
            dtype=int
        )
        for drug1 in drugs:
            for drug2 in drugs:
                overlap = len(disease_sets[drug1] & disease_sets[drug2])
                overlap_matrix.loc[drug1, drug2] = overlap
        
        comparison = {
            'results': results,
            'common_diseases': common_diseases,
            'unique_diseases': unique_diseases,
            'overlap_matrix': overlap_matrix,
            'disease_sets': disease_sets
        }
        
        return comparison, None
        
    except Exception as e:
        return None, f"Comparison error: {str(e)}"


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
