import pandas as pd
import numpy as np
from pathlib import Path
from typing import List, Dict, Tuple, Optional

class DrugCombinationModel:
    def __init__(self):
        self.base_dir = Path(__file__).parent.parent
        self.data_dir = self.base_dir / 'data'
        # Simulated interaction database for prototype
        self.interactions = {
            frozenset(['Aspirin', 'Warfarin']): {
                'severity': 'Critical',
                'description': 'Increased risk of bleeding.',
                'mechanism': 'Pharmacodynamic synergism (anticoagulant effects)',
                'recommendation': 'Avoid combination or monitor INR closely.'
            },
            frozenset(['Sildenafil', 'Nitroglycerin']): {
                'severity': 'Contraindicated',
                'description': 'Risk of severe hypotension (low blood pressure).',
                'mechanism': 'Synergistic vasodilation (NO pathway)',
                'recommendation': 'Do not use together.'
            },
            frozenset(['Metformin', 'Insulin']): {
                'severity': 'Moderate',
                'description': 'Increased risk of hypoglycemia.',
                'mechanism': 'Additive hypoglycemic effect',
                'recommendation': 'Monitor blood glucose levels.'
            },
            frozenset(['Atorvastatin', 'Gemfibrozil']): {
                'severity': 'High',
                'description': 'Increased risk of myopathy/rhabdomyolysis.',
                'mechanism': 'Pharmacokinetic interaction (OATP1B1 inhibition)',
                'recommendation': 'Use alternative or monitor closely.'
            },
            frozenset(['Simvastatin', 'Amlodipine']): {
                'severity': 'Moderate',
                'description': 'Increased exposure to Simvastatin.',
                'mechanism': 'CYP3A4 inhibition',
                'recommendation': 'Limit simvastatin dose to 20mg daily.'
            }
        }

    def analyze_combination(self, drug_list: List[str]) -> Dict:
        """Analyze a list of drugs for interactions."""
        results = {
            'interactions': [],
            'synergy_score': 0.0,
            'safety_alert': 'Low Risk',
            'summary': 'No known major interactions found.'
        }
        
        if len(drug_list) < 2:
            return results

        found_issues = []
        max_severity = 0
        
        # Check pairs
        for i in range(len(drug_list)):
            for j in range(i + 1, len(drug_list)):
                d1, d2 = drug_list[i], drug_list[j]
                pair = frozenset([d1, d2])
                
                if pair in self.interactions:
                    info = self.interactions[pair]
                    results['interactions'].append({
                        'pair': f"{d1} + {d2}",
                        'severity': info['severity'],
                        'description': info['description'],
                        'mechanism': info['mechanism'],
                        'recommendation': info['recommendation']
                    })
                    
                    found_issues.append(info['severity'])
                    
                    # Update max severity for overall alert
                    if info['severity'] == 'Contraindicated': max_severity = 3
                    elif info['severity'] == 'Critical': max_severity = max(max_severity, 2.5)
                    elif info['severity'] == 'High': max_severity = max(max_severity, 2)
                    elif info['severity'] == 'Moderate': max_severity = max(max_severity, 1)

        # Set overall alert
        if max_severity >= 3:
            results['safety_alert'] = 'CONTRAINDICATED'
        elif max_severity >= 2:
            results['safety_alert'] = 'High Risk'
        elif max_severity >= 1:
            results['safety_alert'] = 'Moderate Risk'
            
        if found_issues:
            results['summary'] = f"Found {len(found_issues)} interaction(s)."
            
        # Mock Synergy Prediction for Research
        # In real app, this would use a deep learning model like DeepSynergy
        results['synergy_probability'] = np.random.uniform(0.1, 0.9)  # Placeholder
        
        return results

_combo_model = DrugCombinationModel()

def get_combo_model():
    return _combo_model
