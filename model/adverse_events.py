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
        """Load AE data. For prototype, we use a curated dictionary if DB missing."""
        # In a real app, this would load a processed FAERS parquet file
        # Here we seed with common drugs for demonstration
        self.ae_db = {
            'Metformin': {
                'common': ['Gastrointestinal discomfort', 'Nausea', 'Diarrhea'],
                'serious': ['Lactic acidosis (very rare)', 'Vitamin B12 deficiency'],
                'risk_score': 1.2,
                'risk_level': 'Low Risk'
            },
            'Aspirin': {
                'common': ['Heartburn', 'Nausea', 'Upset stomach'],
                'serious': ['GI bleeding', 'Ulceration', 'Tinnitus'],
                'risk_score': 2.5,
                'risk_level': 'Moderate Risk'
            },
            'Lisinopril': {
                'common': ['Dry cough', 'Dizziness', 'Headache'],
                'serious': ['Angioedema', 'Hyperkalemia', 'Renal impairment'],
                'risk_score': 2.1,
                'risk_level': 'Moderate Risk'
            },
            'Atorvastatin': {
                'common': ['Muscle pain', 'Diarrhea', 'Nausea'],
                'serious': ['Rhabdomyolysis', 'Liver toxicity'],
                'risk_score': 2.8,
                'risk_level': 'Moderate Risk'
            },
             'Clozapine': {
                'common': ['Drowsiness', 'Dizziness', 'Headache'],
                'serious': ['Agranulocytosis', 'Myocarditis', 'Seizures'],
                'risk_score': 4.5,
                'risk_level': 'High Risk'
            }
        }
    
    def predict_adverse_events(self, drug_name: str) -> Dict:
        """Predict AEs for a drug."""
        # 1. Check known database
        if drug_name in self.ae_db:
            return self.ae_db[drug_name]
        
        # 2. Heuristic prediction based on similar drugs (mock logic for now)
        # In full implementation, we'd use the similarity model here
        return {
            'common': ['Nausea', 'Headache', 'Dizziness'],
            'serious': ['None predicted with high confidence'],
            'risk_score': 1.5,
            'risk_level': 'Low Risk (Predicted)'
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
