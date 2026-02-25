import logging
from duckduckgo_search import DDGS
from typing import List, Dict, Optional, Tuple
import urllib.parse
from concurrent.futures import ThreadPoolExecutor, as_completed

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# --- TRUSTED DOMAIN WHITELIST ---
# Evidence from these sources is considered "High Confidence" / "Verified"
TIER_1_DOMAINS = [
    ".gov", ".edu", ".mil",  # Government/Education
    "who.int", "cdc.gov", "fda.gov", "nih.gov", "pubmed.ncbi.nlm.nih.gov", "clinicaltrials.gov",  # Major Health Orgs
    "nature.com", "sciencedirect.com", "thelancet.com", "nejm.org", "bmj.com",  # Top Journals
    "mayoclinic.org", "clevelandclinic.org", "hopkinsmedicine.org"  # Top Hospitals
]

# Evidence from these sources is considered "medium confidence" / "Supported"
TIER_2_DOMAINS = [
    "webmd.com", "healthline.com", "medscape.com", "drugs.com", "rxlist.com",
    "medicalnewstoday.com", "sciencedaily.com",
    "wikipedia.org" # Good for general context, but not "Verified" medical fact
]

class GlobalVerificationModel:
    def __init__(self):
        self.ddgs = DDGS()
        self.max_workers = 3 # For parallel processing if needed

    def _is_trusted(self, url: str) -> str:
        """
        Check if a URL belongs to a trusted domain tier.
        Returns: 'Tier 1', 'Tier 2', or 'Untrusted'
        """
        url_lower = url.lower()
        
        for domain in TIER_1_DOMAINS:
            if domain in url_lower:
                return "Tier 1"
                
        for domain in TIER_2_DOMAINS:
            if domain in url_lower:
                return "Tier 2"
                
        return "Untrusted"

    def _search_variation(self, query: str, max_results: int = 20) -> List[Dict]:
        """Run a single search variation."""
        results = []
        try:
            ddg_gen = self.ddgs.text(query, max_results=max_results)
            if ddg_gen:
                for r in ddg_gen:
                    results.append(r)
        except Exception as e:
            logger.warning(f"Search failed for query '{query}': {e}")
        return results

    def verify_prediction(self, drug: str, disease: str) -> Dict:
        """
        DEEP SEARCH & VERIFICATION STRATEGY
        1. Generates multiple search queries (Mechanism, Clinical Trials, Efficacy).
        2. Aggregates results (~50-60 items).
        3. Filters by Authenticity (Trusted Domains).
        4. Classifies the Link (Verified / Supported / Unverified).
        """
        verified_links = []
        supported_links = []
        all_snippets = []
        
        # 1. Generate Search Variations (Expanded for 100+ results)
        queries = [
            f'"{drug}" "{disease}" clinical trial results',
            f'"{drug}" treatment for "{disease}" mechanism of action',
            f'"{drug}" effective against "{disease}" scientific study',
            f'"{drug}" "{disease}" efficacy data',
            f'"{drug}" "{disease}" adverse events contradiction',
            f'"{drug}" "{disease}" medical hypothesis',
        ]
        
        logger.info(f"Starting Deep Search for {drug} -> {disease}...")
        
        raw_results = []
        # Run searches (fetching ~20 per query * 6 queries = ~120 raw results)
        for q in queries:
            raw_results.extend(self._search_variation(q, max_results=25))
            
        # Deduplicate by URL
        unique_results = {r['href']: r for r in raw_results}
        
        # 2. Filter & Classify
        for url, item in unique_results.items():
            tier = self._is_trusted(url)
            title = item.get('title', 'No Title')
            snippet = item.get('body', '')
            
            evidence_item = {
                "title": title,
                "url": url,
                "snippet": snippet,
                "source_tier": tier
            }
            
            if tier == "Tier 1":
                verified_links.append(evidence_item)
            elif tier == "Tier 2":
                supported_links.append(evidence_item)
            
            all_snippets.append(snippet)

        # 3. Determine Final Status
        status = "Unverified"
        confidence_score = 0
        
        if len(verified_links) > 0:
            status = "✅ Verified" # Found in Gov/Edu/Journal
            confidence_score = 100
        elif len(supported_links) > 2:
             status = "⚠️ Supported" # Found in multiple credible media
             confidence_score = 60
        elif len(supported_links) > 0:
             status = "🤔 Weak Evidence"
             confidence_score = 30
        else:
             status = "❓ Unverified (Novel?)"
             confidence_score = 0

        # Sort evidence by quality
        evidence_summary = verified_links[:5] + supported_links[:5]
        
        return {
            "status": status,
            "confidence_score": confidence_score,
            "evidence_count": len(verified_links) + len(supported_links),
            "tier_1_count": len(verified_links),
            "tier_2_count": len(supported_links),
            "top_evidence": evidence_summary,
            "all_snippets": all_snippets # Useful for LLM summary later if needed
        }

# Global Singleton
_verification_model = None
import streamlit as st

@st.cache_resource
def get_verification_model():
    global _verification_model
    if _verification_model is None:
        _verification_model = GlobalVerificationModel()
    return _verification_model
