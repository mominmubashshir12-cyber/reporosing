"""
Clinical Trials Integration Module
Fetches clinical trial data from ClinicalTrials.gov API
"""

import requests
from typing import List, Dict, Optional, Tuple
import json


def search_clinical_trials(
    drug: str,
    disease: str,
    max_results: int = 5
) -> Tuple[Optional[List[Dict]], Optional[str]]:
    """
    Search for clinical trials involving a drug and disease.
    
    Args:
        drug: Drug name
        disease: Disease name
        max_results: Maximum number of trials to return
    
    Returns:
        Tuple of (trials_list, error_message)
        Each trial is a dict with: title, status, phase, nct_id, url
    """
    try:
        # ClinicalTrials.gov API v2
        base_url = "https://clinicaltrials.gov/api/v2/studies"
        
        # Build query
        query = f"{drug} AND {disease}"
        
        params = {
            'query.term': query,
            'pageSize': max_results,
            'format': 'json',
            'fields': 'NCTId,BriefTitle,OverallStatus,Phase,StudyType'
        }
        
        # Make request
        response = requests.get(base_url, params=params, timeout=10)
        response.raise_for_status()
        
        data = response.json()
        
        # Parse results
        trials = []
        studies = data.get('studies', [])
        
        for study in studies:
            protocol = study.get('protocolSection', {})
            id_module = protocol.get('identificationModule', {})
            status_module = protocol.get('statusModule', {})
            design_module = protocol.get('designModule', {})
            
            trial = {
                'nct_id': id_module.get('nctId', 'N/A'),
                'title': id_module.get('briefTitle', 'No title'),
                'status': status_module.get('overallStatus', 'Unknown'),
                'phase': ', '.join(design_module.get('phases', ['N/A'])),
                'study_type': design_module.get('studyType', 'N/A'),
                'url': f"https://clinicaltrials.gov/study/{id_module.get('nctId', '')}"
            }
            
            trials.append(trial)
        
        if not trials:
            # If API returns nothing, fallback to broad search
            broad_results = search_broad_clinical_trials(drug, disease, max_results)
            return broad_results, None
            
        # Combine with broad search for coverage
        broad_trials = search_broad_clinical_trials(drug, disease, max_results=2)
        
        # Deduplicate based on URL or Title similarity could be added here
        # For now, just append non-duplicates loosely
        existing_urls = {t['url'] for t in trials}
        for bt in broad_trials:
            if bt['url'] not in existing_urls:
                trials.append(bt)

        return trials, None
        
    except Exception as e:
        # Fallback to broad search on API failure
        broad_results = search_broad_clinical_trials(drug, disease, max_results)
        return broad_results, None

def search_broad_clinical_trials(drug: str, disease: str, max_results: int = 5) -> List[Dict]:
    """
    Broad search for clinical trials using DuckDuckGo to catch 
    EU, WHO, and other registries not in ClinicalTrials.gov API.
    """
    from duckduckgo_search import DDGS
    trials = []
    try:
        ddgs = DDGS()
        # Expanded Targeted search for global registries & general trial mentions
        # Removed strict 'site:' restriction to allow finding trials mentioned in news/journals too
        query = f'"{drug}" "{disease}" clinical trial registry OR site:clinicaltrialsregister.eu OR site:who.int OR site:chictr.org.cn OR "study recruiting"'
        
        # Fetch up to 50 results from web to ensure we catch international data
        results = ddgs.text(query, max_results=50)
        
        if results:
            for r in results[:max_results]: # Return requested amount
                trials.append({
                    'nct_id': "External Source",
                    'title': r.get('title', 'External Trial Result'),
                    'status': "Check Source",
                    'phase': "See Link",
                    'study_type': "Interventional",
                    'url': r.get('href', '#')
                })
    except Exception as e:
        pass
        
    return trials


def get_trial_status_color(status: str) -> str:
    """Get color code for trial status."""
    status_lower = status.lower()
    
    if 'recruiting' in status_lower:
        return "#00F2C2" # Green/Teal
    elif 'active' in status_lower and 'not recruiting' in status_lower:
        return "#FFB3BA" # Light Red/Pink (Warning)
    elif 'completed' in status_lower:
        return "#3498db" # Blue
    elif 'terminated' in status_lower or 'withdrawn' in status_lower:
        return "#FF5252" # Red
    elif 'suspended' in status_lower:
        return "#FFA500" # Orange
    else:
        return "#A0A0B0" # Grey


def get_phase_color(phase: str) -> str:
    """Get color for trial phase."""
    phase_lower = phase.lower()
    
    if 'phase 4' in phase_lower or 'phase iv' in phase_lower:
        return "success"  # Green
    elif 'phase 3' in phase_lower or 'phase iii' in phase_lower:
        return "info"  # Blue
    elif 'phase 2' in phase_lower or 'phase ii' in phase_lower:
        return "warning"  # Yellow
    elif 'phase 1' in phase_lower or 'phase i' in phase_lower:
        return "error"  # Red
    else:
        return "secondary"  # Gray


def format_trial_summary(trial: Dict) -> str:
    """Format trial as markdown summary."""
    summary = f"""
### {trial['title']}

- **NCT ID**: [{trial['nct_id']}]({trial['url']})
- **Status**: {trial['status']}
- **Phase**: {trial['phase']}
- **Type**: {trial['study_type']}
"""
    return summary.strip()


# ========== TESTING ==========

if __name__ == "__main__":
    print("=== Clinical Trials API Test ===\n")
    
    # Test 1: Search for Metformin and Type 2 Diabetes
    print("Test 1: Metformin for Type 2 Diabetes")
    print("-" * 50)
    trials, error = search_clinical_trials("Metformin", "Type 2 Diabetes", max_results=3)
    
    if error:
        print(f"Error: {error}")
    elif not trials:
        print("No trials found")
    else:
        print(f"Found {len(trials)} trials:\n")
        for i, trial in enumerate(trials, 1):
            print(f"{i}. {trial['title']}")
            print(f"   Status: {trial['status']}")
            print(f"   Phase: {trial['phase']}")
            print(f"   URL: {trial['url']}")
            print()
