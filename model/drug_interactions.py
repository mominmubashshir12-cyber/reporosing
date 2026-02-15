"""
Drug-Drug Interactions Module
Provides interaction warnings for common drug combinations
"""

from typing import List, Dict, Optional, Tuple


# Drug interaction database (common interactions)
DRUG_INTERACTIONS = {
    "Warfarin": {
        "major": {
            "Aspirin": "Increased bleeding risk",
            "Ibuprofen": "Increased bleeding risk",
            "Metformin": "Hypoglycemia risk (monitor INR)",
        },
        "moderate": {
            "Atorvastatin": "Increased warfarin effect",
        }
    },
    "Aspirin": {
        "major": {
            "Warfarin": "Severe bleeding risk",
            "Ibuprofen": "Increased GI bleeding risk",
        },
        "moderate": {
            "Lisinopril": "Reduced antihypertensive effect",
        }
    },
    "Metformin": {
        "major": {
            "Insulin": "Severe hypoglycemia risk",
        },
        "moderate": {
            "Warfarin": "Monitor blood glucose",
            "Lisinopril": "Enhanced hypoglycemic effect",
        }
    },
    "Ibuprofen": {
        "major": {
            "Aspirin": "Increased GI bleeding",
            "Warfarin": "Severe bleeding risk",
        },
        "moderate": {
            "Lisinopril": "Reduced antihypertensive effect",
        }
    },
    "Atorvastatin": {
        "major": {
            "Sildenafil": "Increased statin levels (rhabdomyolysis risk)",
        },
        "moderate": {
            "Warfarin": "Monitor INR closely",
        }
    },
    "Lisinopril": {
        "moderate": {
            "Ibuprofen": "Reduced blood pressure control",
            "Aspirin": "Reduced antihypertensive effect",
            "Metformin": "Enhanced hypoglycemic effect",
        }
    },
    "Sildenafil": {
        "major": {
            "Atorvastatin": "Increased risk of side effects",
        }
    },
    "Insulin": {
        "major": {
            "Metformin": "Severe hypoglycemia risk",
        },
        "moderate": {
            "Lisinopril": "Enhanced hypoglycemic effect",
        }
    },
    "Levothyroxine": {
        "moderate": {
            "Warfarin": "Altered anticoagulation",
            "Insulin": "May require insulin dose adjustment",
        }
    },
    "Thalidomide": {
        "major": {
            "Warfarin": "Increased bleeding or clotting risk",
        }
    }
}


def check_interactions(drug1: str, drug2: str) -> Tuple[Optional[Dict], Optional[str]]:
    """
    Check for interactions between two drugs.
    
    Args:
        drug1: First drug name
        drug2: Second drug name
    
    Returns:
        Tuple of (interaction_dict, error_message)
        interaction_dict contains: 'severity', 'description'
    """
    try:
        # Normalize names
        drug1_lower = drug1.lower().strip()
        drug2_lower = drug2.lower().strip()
        
        # Find matching drugs in database
        matched_drug1 = None
        matched_drug2 = None
        
        for db_drug in DRUG_INTERACTIONS.keys():
            if db_drug.lower() in drug1_lower or drug1_lower in db_drug.lower():
                matched_drug1 = db_drug
            if db_drug.lower() in drug2_lower or drug2_lower in db_drug.lower():
                matched_drug2 = db_drug
        
        if not matched_drug1 or not matched_drug2:
            return None, f"Interaction data not available for this combination"
        
        # Check both directions
        interaction = None
        severity = None
        
        # Check drug1 -> drug2
        if matched_drug1 in DRUG_INTERACTIONS:
            if matched_drug2 in DRUG_INTERACTIONS[matched_drug1].get('major', {}):
                interaction = DRUG_INTERACTIONS[matched_drug1]['major'][matched_drug2]
                severity = "MAJOR"
            elif matched_drug2 in DRUG_INTERACTIONS[matched_drug1].get('moderate', {}):
                interaction = DRUG_INTERACTIONS[matched_drug1]['moderate'][matched_drug2]
                severity = "MODERATE"
        
        # Check drug2 -> drug1 if not found
        if not interaction and matched_drug2 in DRUG_INTERACTIONS:
            if matched_drug1 in DRUG_INTERACTIONS[matched_drug2].get('major', {}):
                interaction = DRUG_INTERACTIONS[matched_drug2]['major'][matched_drug1]
                severity = "MAJOR"
            elif matched_drug1 in DRUG_INTERACTIONS[matched_drug2].get('moderate', {}):
                interaction = DRUG_INTERACTIONS[matched_drug2]['moderate'][matched_drug1]
                severity = "MODERATE"
        
        if interaction:
            return {
                'severity': severity,
                'description': interaction,
                'drug1': matched_drug1,
                'drug2': matched_drug2
            }, None
        else:
            return None, "No known significant interactions"
        
    except Exception as e:
        return None, f"Error checking interactions: {str(e)}"


def get_all_interactions(drug_name: str) -> Tuple[Optional[Dict], Optional[str]]:
    """
    Get all known interactions for a drug.
    
    Args:
        drug_name: Name of the drug
    
    Returns:
        Tuple of (interactions_dict, error_message)
    """
    try:
        drug_lower = drug_name.lower().strip()
        
        # Find matching drug
        matched_drug = None
        for db_drug in DRUG_INTERACTIONS.keys():
            if db_drug.lower() in drug_lower or drug_lower in db_drug.lower():
                matched_drug = db_drug
                break
        
        if not matched_drug:
            return None, f"Interaction data not available for '{drug_name}'"
        
        interactions = DRUG_INTERACTIONS[matched_drug]
        
        return {
            'drug': matched_drug,
            'major': interactions.get('major', {}),
            'moderate': interactions.get('moderate', {})
        }, None
        
    except Exception as e:
        return None, f"Error fetching interactions: {str(e)}"


# ========== TESTING ==========

if __name__ == "__main__":
    print("=== Drug Interactions Test ===\n")
    
    # Test pairwise interaction
    print("Test 1: Warfarin + Aspirin")
    print("-" * 50)
    result, error = check_interactions("Warfarin", "Aspirin")
    if error:
        print(f"Error: {error}")
    else:
        print(f"Severity: {result['severity']}")
        print(f"Description: {result['description']}")
    
    print("\n\nTest 2: All interactions for Metformin")
    print("-" * 50)
    result, error = get_all_interactions("Metformin")
    if error:
        print(f"Error: {error}")
    else:
        print(f"Major interactions: {len(result['major'])}")
        print(f"Moderate interactions: {len(result['moderate'])}")
        for drug, desc in result['major'].items():
            print(f"  - {drug}: {desc}")
