import logging
import requests
import urllib.parse
from duckduckgo_search import DDGS
from typing import List, Dict, Optional

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class WebSearchModel:
    def __init__(self):
        self.headers = {
            "User-Agent": "DrugRepurposingApp/2.0 (Analysis Tool)"
        }
        # Initialize DDG Session
        self.ddgs = DDGS()

    def search_web(self, query: str) -> List[Dict]:
        """
        Broad Web Search using DuckDuckGo.
        Returns general web results with fallback logic for reliability.
        """
        results = []
        try:
            # Try primary search
            ddg_results = list(self.ddgs.text(query, max_results=5))
            
            # Fallback 1: Append "drug" to query if no results
            if not ddg_results and len(query.split()) == 1:
                logger.info(f"Retrying search with fallback: {query} medicine")
                ddg_results = list(self.ddgs.text(f"{query} drug research", max_results=5))
            
            # Fallback 2: Try news search as a proxy for web search if text still empty
            if not ddg_results:
                logger.info(f"Falling back to news results for: {query}")
                news_res = list(self.ddgs.news(query, max_results=3))
                for nr in news_res:
                    results.append({
                        "Headline": f"[News] {nr.get('title', 'No Title')}",
                        "Source": nr.get('source', 'News Source'),
                        "Link": nr.get('url', '#'),
                        "Excerpt": nr.get('body', '')[:200] + "...",
                        "Published": nr.get('date', 'Recent')
                    })
                return results

            if ddg_results:
                for r in ddg_results:
                    results.append({
                        "Headline": r.get('title', 'No Title'),
                        "Source": "Web Results",
                        "Link": r.get('href', '#'),
                        "Excerpt": r.get('body', '')[:200] + "...",
                        "Published": "Recent"
                    })
            else:
                logger.warning(f"No results found for query: {query}")

        except Exception as e:
            logger.error(f"Error in web search: {e}")
            
        return results

    def search_news(self, query: str) -> List[Dict]:
        """
        Search News using DuckDuckGo News Search.
        Provides Real-Time articles.
        """
        results = []
        try:
            # DuckDuckGo News Search
            ddg_news = self.ddgs.news(query, max_results=5)
            
            if ddg_news:
                for r in ddg_news:
                    # DDG News result keys: date, title, body, url, source, image
                    results.append({
                        "Headline": r.get('title', 'No Title'),
                        "Source": r.get('source', 'News Source'),
                        "Link": r.get('url', '#'),
                        "Excerpt": r.get('body', '')[:150] + "...",
                        "Published": r.get('date', 'Recent')[:10]  # Just date part
                    })
        except Exception as e:
            logger.error(f"Error in DDG news search: {e}")
            
        return results

    def search_patents(self, query: str) -> List[Dict]:
        """
        Search patents via Google Patents/Espacenet links + DDG Patent Search.
        """
        q_encoded = urllib.parse.quote(query)
        google_patents_link = f"https://patents.google.com/?q={q_encoded}"
        espacenet_link = f"https://worldwide.espacenet.com/patent/search?q={q_encoded}"
        
        results = [
            {
                "Headline": f"Search Patents for '{query}' on Google Patents",
                "Source": "Google Patents",
                "Link": google_patents_link,
                "Excerpt": "Direct link to Google's specialized patent search engine.",
                "Published": "External Tool"
            },
            {
                "Headline": f"Search Patents for '{query}' on Espacenet",
                "Source": "Espacenet",
                "Link": espacenet_link,
                "Excerpt": "Direct link to worldwide patent database.",
                "Published": "External Tool"
            }
        ]
        
        # Try to find recent patent news via DDG
        try:
            ddg_patents = self.ddgs.text(f"{query} patent application", max_results=3)
            for r in ddg_patents:
                 if "patent" in r.get('title', '').lower() or "patent" in r.get('body', '').lower():
                    results.append({
                        "Headline": f"[Web] {r.get('title')}",
                        "Source": "Patent Web Search",
                        "Link": r.get('href'),
                        "Excerpt": r.get('body', '')[:150] + "...",
                        "Published": "Recent Web Hit"
                    })
        except:
            pass
            
        return results

    def calculate_novelty_score(self, drug_name: str, disease_context: Optional[str] = None) -> Dict:
        """
        Calculate a 'Novelty Score' based on search volume and patent density.
        If 'disease_context' is provided, scores the specific Drug-Disease pair.
        """
        try:
            search_term = f'"{drug_name}"'
            if disease_context:
                search_term = f'"{drug_name}" AND "{disease_context}"'
            
            # 1. News Count (Hype)
            news_res = self.search_news(search_term) 
            news_count = len(news_res) # 0 to 5
            
            # 2. Patent Count (IP Density)
            # Use search_patents helper but look for direct hits
            patent_res = self.search_patents(drug_name)
            # Filter for actual web results, not just the static Google/Espacenet links
            patent_count = len([p for p in patent_res if "[Web]" in p['Headline']])
            
            # 3. Scientific/Web Count
            web_res = self.search_web(f"{search_term} mechanism of action")
            science_count = len(web_res)

            # Scoring Logic (Normalized to 0-100)
            hype_score = min(100, (news_count / 5) * 100)
            ip_density = min(100, (patent_count / 3) * 100) 
            knowledge_score = min(100, (science_count / 5) * 100)
            
            if disease_context:
                # For specific pair: High novelty means LOW mentions
                novelty_score = max(0, 100 - (hype_score * 0.4 + ip_density * 0.4 + knowledge_score * 0.2))
            else:
                # For drug generally: High novelty means obscure drug
                novelty_score = max(0, 100 - (hype_score * 0.5 + ip_density * 0.3 + knowledge_score * 0.2))

            status = "Hidden Gem"
            if novelty_score < 40:
                status = "Well Established"
            elif novelty_score < 75:
                status = "Emerging"
            
            return {
                "drug": drug_name,
                "disease": disease_context,
                "news_count_proxy": news_count,
                "patent_count_proxy": patent_count,
                "novelty_score": round(novelty_score, 1),
                "hype_score": round(hype_score, 1),
                "ip_density": round(ip_density, 1),
                "status": status
            }
            
        except Exception as e:
            logger.error(f"Error calculating novelty: {e}")
            return {
                "drug": drug_name,
                "novelty_score": 0,
                "hype_score": 0,
                "ip_density": 0,
                "news_count_proxy": 0,
                "patent_count_proxy": 0,
                "status": "Error",
                "error": str(e)
            }

# Global instance
_web_search_model = None
import streamlit as st

@st.cache_resource
def get_web_search_model():
    global _web_search_model
    if _web_search_model is None:
        _web_search_model = WebSearchModel()
    return _web_search_model
