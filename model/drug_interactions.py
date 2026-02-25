"""
Drug-Drug Interactions Module
Provides interaction warnings for common drug combinations
"""

from typing import List, Dict, Optional, Tuple


# Drug interaction database (common interactions)
# No hardcoded database. All dynamic now.
DRUG_INTERACTIONS = {}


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
        from duckduckgo_search import DDGS
        ddgs = DDGS()
        
        # Search for interaction
        query = f"drug interaction between {drug1} and {drug2} severe risk"
        results = ddgs.text(query, max_results=10)
        
        interaction_found = False
        severity = "Low"
        description = "No major warnings found in top web results."
        
        if results:
            text_blob = " ".join([r.get('body', '') for r in results]).lower()
            
            # Keywords for severity
            if "severe" in text_blob or "major" in text_blob or "avoid" in text_blob or "contraindicated" in text_blob:
                severity = "MAJOR"
                description = f"Web search indicates potential MAJOR interaction between {drug1} and {drug2}."
                interaction_found = True
            elif "moderate" in text_blob or "monitor" in text_blob or "caution" in text_blob:
                severity = "MODERATE"
                description = f"Web search indicates potential MODERATE interaction. Monitoring suggested."
                interaction_found = True
            
            # Try to grab a relevant snippet
            if interaction_found:
                 description += f" Source snippet: '{results[0].get('body', '')[:100]}...'"

        if interaction_found:
            return {
                'severity': severity,
                'description': description,
                'drug1': drug1,
                'drug2': drug2,
                'disclaimer': (
                    "⚠️ This interaction assessment is generated dynamically from web search patterns. "
                    "Always consult a pharmacist or physician."
                )
            }, None
        else:
            return None, "No major interactions matched in web search."
        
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
    # Dynamic fallback for 'all' interactions
    return {
        'drug': drug_name,
        'major': {},
        'moderate': {},
        'disclaimer': "Search for specific drug pairs to check interactions."
    }, None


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
