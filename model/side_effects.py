"""
Drug Side Effects Module
Provides side effects information for common drugs
"""

from typing import List, Dict, Optional, Tuple


# Simplified side effects database (common drugs)
SIDE_EFFECTS_DB = {
    "Metformin": {
        "common": ["Nausea", "Diarrhea", "Stomach upset", "Metallic taste"],
        "serious": ["Lactic acidosis (rare)", "Vitamin B12 deficiency"],
        "frequency": "Very common (>10%)",
        "severity": "Mostly mild"
    },
    "Aspirin": {
        "common": ["Stomach irritation", "Heartburn", "Nausea", "Easy bruising"],
        "serious": ["Gastrointestinal bleeding", "Allergic reactions", "Reye's syndrome (children)"],
        "frequency": "Common (1-10%)",
        "severity": "Mild to moderate"
    },
    "Ibuprofen": {
        "common": ["Stomach pain", "Heartburn", "Nausea", "Dizziness"],
        "serious": ["GI bleeding", "Kidney problems", "Cardiovascular risks"],
        "frequency": "Common (1-10%)",
        "severity": "Mild to moderate"
    },
    "Sildenafil": {
        "common": ["Headache", "Flushing", "Indigestion", "Nasal congestion", "Vision changes"],
        "serious": ["Priapism", "Sudden vision/hearing loss", "Heart problems"],
        "frequency": "Very common (>10%)",
        "severity": "Mild to moderate"
    },
    "Thalidomide": {
        "common": ["Drowsiness", "Dizziness", "Constipation", "Peripheral neuropathy"],
        "serious": ["Severe birth defects", "Blood clots", "Nerve damage"],
        "frequency": "Common (1-10%)",
        "severity": "Severe (requires strict monitoring)"
    },
    "Warfarin": {
        "common": ["Easy bruising", "Minor bleeding"],
        "serious": ["Major bleeding", "Skin necrosis", "Purple toe syndrome"],
        "frequency": "Common (1-10%)",
        "severity": "Can be severe"
    },
    "Insulin": {
        "common": ["Hypoglycemia", "Weight gain", "Injection site reactions"],
        "serious": ["Severe hypoglycemia", "Hypokalemia"],
        "frequency": "Very common (>10%)",
        "severity": "Mild to severe"
    },
    "Atorvastatin": {
        "common": ["Muscle pain", "Joint pain", "Diarrhea", "Headache"],
        "serious": ["Rhabdomyolysis", "Liver problems"],
        "frequency": "Common (1-10%)",
        "severity": "Mild to moderate"
    },
    "Lisinopril": {
        "common": ["Dry cough", "Dizziness", "Headache", "Fatigue"],
        "serious": ["Angioedema", "Kidney problems", "High potassium"],
        "frequency": "Common (1-10%)",
        "severity": "Mild to moderate"
    },
    "Levothyroxine": {
        "common": ["Hair loss (temporary)", "Weight changes", "Headache"],
        "serious": ["Cardiovascular effects", "Bone loss (long-term)"],
        "frequency": "Uncommon (<1%)",
        "severity": "Mostly mild"
    },
    "Adrenaline": {
        "common": ["Anxiety", "Tremors", "Palpitations", "Headache"],
        "serious": ["Hypertension", "Cardiac arrhythmia", "Pulmonary edema"],
        "frequency": "Very common (>10%)",
        "severity": "Moderate to Severe"
    },
    "Epinephrine": {
        "common": ["Anxiety", "Tremors", "Palpitations", "Headache"],
        "serious": ["Hypertension", "Cardiac arrhythmia", "Pulmonary edema"],
        "frequency": "Very common (>10%)",
        "severity": "Moderate to Severe"
    }
}


def get_side_effects(drug_name: str) -> Tuple[Optional[Dict], Optional[str]]:
    """
    Get side effects information for a drug.
    
    Args:
        drug_name: Name of the drug
    
    Returns:
        Tuple of (side_effects_dict, error_message)
        side_effects_dict contains common, serious, frequency, severity
    """
    try:
        # Simple fuzzy matching - check if drug name is in our database
        drug_name_lower = drug_name.lower().strip()
        
        for db_drug, effects in SIDE_EFFECTS_DB.items():
            if db_drug.lower() in drug_name_lower or drug_name_lower in db_drug.lower():
                return effects, None
        
        # Drug not found in database
        return None, f"Detailed safety data not yet available for '{drug_name}'"
        
    except Exception as e:
        return None, f"Error fetching side effects: {str(e)}"


def get_safety_rating(drug_name: str) -> str:
    """Get a simple safety rating string for a drug."""
    effects, _ = get_side_effects(drug_name)
    
    if not effects:
        return "Unknown"
    
    severity = effects.get('severity', '').lower()
    
    if 'severe' in severity:
        return "High Risk"
    elif 'moderate' in severity:
        return "Moderate Risk"
    else:
        return "Low Risk"


def format_side_effects(drug_name: str) -> str:
    """Format side effects as markdown string."""
    effects, error = get_side_effects(drug_name)
    
    if error:
        return f"Info: Safety data is being expanded. Currently available for select drugs."
    
    safety = get_safety_rating(drug_name)
    
    output = f"### {safety} Profile: {drug_name}\n\n"
    
    output += "**Common Side Effects:**\n"
    for effect in effects['common']:
        output += f"- {effect}\n"
    
    output += "\n**Serious Side Effects (Rare):**\n"
    for effect in effects['serious']:
        output += f"- {effect}\n"
    
    output += f"\n**Frequency:** {effects['frequency']}\n"
    output += f"**Severity:** {effects['severity']}\n"
    
    return output


# ========== TESTING ==========

if __name__ == "__main__":
    print("=== Side Effects Database Test ===\n")
    
    test_drugs = ["Metformin", "Aspirin", "Unknown Drug"]
    
    for drug in test_drugs:
        print(f"\nTesting: {drug}")
        print("-" * 50)
        effects, error = get_side_effects(drug)
        
        if error:
            print(f"Error: {error}")
        else:
            print(f"Safety Rating: {get_safety_rating(drug)}")
            print(f"Common: {', '.join(effects['common'][:3])}")
            print(f"Severity: {effects['severity']}")
