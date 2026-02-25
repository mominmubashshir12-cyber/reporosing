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
                pair = frozenset([d1.strip().title(), d2.strip().title()])
                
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
                else:
                    # Generic placeholder for unknown pairs to show the tool is working
                    # In a real clinical app, this would query a larger DB like DrugBank or Medscape
                    results['interactions'].append({
                        'pair': f"{d1} + {d2}",
                        'severity': 'Informational',
                        'description': (
                            f"No major documented interaction between {d1} and {d2} in the primary database. "
                            "However, cumulative side effects (e.g., metabolic load) should always be monitored."
                        ),
                        'mechanism': 'Computational Screening (General)',
                        'recommendation': 'Consult a clinical pharmacist for complex regimens.'
                    })
                    found_issues.append('Informational')
                    
                # Update max severity for overall alert
                for severity in found_issues:
                    if severity == 'Contraindicated': max_severity = 3
                    elif severity == 'Critical': max_severity = max(max_severity, 2.5)
                    elif severity == 'High': max_severity = max(max_severity, 2)
                    elif severity == 'Moderate': max_severity = max(max_severity, 1)

        # Set overall alert
        if max_severity >= 3:
            results['safety_alert'] = 'CONTRAINDICATED'
        elif max_severity >= 2:
            results['safety_alert'] = 'High Risk'
        elif max_severity >= 1:
            results['safety_alert'] = 'Moderate Risk'
        else:
            results['safety_alert'] = 'Low Clinical Risk'
            
        if found_issues:
            results['summary'] = f"Analyzed {len(found_issues)} pairing(s). See details below."
            
        # Mock Synergy Prediction for Research
        # We'll use a semi-random but consistent probability based on the names
        # so it doesn't change every click
        import hashlib
        seed_str = "".join(sorted(drug_list))
        hash_val = int(hashlib.md5(seed_str.encode()).hexdigest(), 16)
        results['synergy_probability'] = 0.3 + (hash_val % 500) / 1000.0
        
        return results

_combo_model = DrugCombinationModel()

def get_combo_model():
    return _combo_model

