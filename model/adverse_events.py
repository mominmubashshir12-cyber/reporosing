import pandas as pd
import numpy as np
from pathlib import Path
from typing import List, Dict, Tuple, Optional
import json

class AdverseEventModel:
    def __init__(self):
        self.base_dir = Path(__file__).parent.parent
        self.data_dir = self.base_dir / 'data'
        self.ae_db = {}
        self.severity_map = {
            'Death': 5,
            'Life-threatening': 4,
            'Hospitalization': 3,
            'Disability': 3,
            'Required Intervention': 2,
            'Other': 1
        }
        self._load_data()

    def _load_data(self):
        """No static data loaded. All dynamic."""
        pass
    
    def predict_adverse_events(self, drug_name: str) -> Dict:
        """
        Dynamically fetch AE profile using Web Search.
        No hardcoded database.
        """
        from duckduckgo_search import DDGS
        
        common_effects = set()
        serious_effects = set()
        risk_score = 0.0
        
        try:
            ddgs = DDGS()
            # 1. Search for Common Side Effects
            results_common = ddgs.text(f"common side effects of {drug_name}", max_results=10)
            if results_common:
                # Simple keyword extraction (naive NLP)
                text_blob = " ".join([r.get('body', '') for r in results_common]).lower()
                
                # List of common symptoms to scan for
                common_tokens = ['nausea', 'headache', 'dizziness', 'diarrhea', 'fatigue', 'rash', 'vomiting', 'pain', 'insomnia', 'drowsiness']
                for token in common_tokens:
                    if token in text_blob:
                        common_effects.add(token.capitalize())
                        risk_score += 0.2
            
            # 2. Search for Serious/Severe/Blackbox
            results_severe = ddgs.text(f"severe adverse events black box warning {drug_name}", max_results=10)
            if results_severe:
                text_blob = " ".join([r.get('body', '') for r in results_severe]).lower()
                
                severe_tokens = ['death', 'stroke', 'heart attack', 'failure', 'bleeding', 'cancer', 'seizure', 'coma', 'anaphylaxis', 'toxicity']
                for token in severe_tokens:
                    if token in text_blob:
                        serious_effects.add(token.capitalize() + " (Mentioned in web results)")
                        risk_score += 1.5

        except Exception as e:
            common_effects.add("Error fetching data")
        
        # Fallback if web search returns nothing (don't return empty)
        if not common_effects and not serious_effects:
             common_effects.add("Check official label")
             
        # Determine Risk Level
        risk_level = "Low Risk"
        if risk_score > 4:
            risk_level = "High Risk"
        elif risk_score > 2:
            risk_level = "Moderate Risk"
            
        return {
            'common': list(common_effects) if common_effects else ["See official sources"],
            'serious': list(serious_effects) if serious_effects else ["None flagged in top results"],
            'risk_score': round(min(risk_score, 10), 1),
            'risk_level': f"{risk_level} (Web Estimated)"
        }

    def get_interaction_risk(self, drug1: str, drug2: str) -> Dict:
        """Check for potentially dangerous interactions."""
        # Simplified interaction checker
        high_risk_pairs = [
            ('Aspirin', 'Warfarin'),
            ('Sildenafil', 'Nitroglycerin'),
            ('Metformin', 'Contrast Dye')
        ]
        
        pair = tuple(sorted([drug1, drug2]))
        if pair in high_risk_pairs:
            return {
                'severity': 'High',
                'description': 'Major interaction prediction',
                'recommendation': 'Avoid combination'
            }
        return {'severity': 'Low', 'description': 'No major interaction found', 'recommendation': 'Monitor'}

_ae_model = AdverseEventModel()

import streamlit as st

@st.cache_resource
def get_ae_model():
    return _ae_model
