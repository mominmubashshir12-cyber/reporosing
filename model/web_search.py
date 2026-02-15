import logging
import requests
import os

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# --- CONFIGURATION ---
# Replace with your actual key or use environment variable
SERPAPI_KEY = "your_key_here" 

class WebSearchModel:
    def __init__(self):
        # We don't need a persistent session object for requests, but can keep one if desired.
        pass

    def search_web(self, query: str) -> list:
        url = "https://serpapi.com/search"
        params = {
            "engine": "google",
            "q": query + " drug repurposing research",
            "api_key": SERPAPI_KEY,
            "num": 10
        }
        try:
            response = requests.get(url, params=params)
            response.raise_for_status()
            data = response.json()
            results = []
            for item in data.get("organic_results", []):
                results.append({
                    "Headline": item.get("title"),
                    "Source": item.get("displayed_link"),
                    "Published": item.get("date", "N/A"),
                    "Excerpt": item.get("snippet"),
                    "Link": item.get("link")
                })
            return results
        except Exception as e:
            logger.error(f"Error in web search: {e}")
            return []

    def search_news(self, query: str) -> list:
        url = "https://serpapi.com/search"
        params = {
            "engine": "google_news",
            "q": query,
            "api_key": SERPAPI_KEY,
            "num": 10
        }
        try:
            response = requests.get(url, params=params)
            response.raise_for_status()
            data = response.json()
            results = []
            for item in data.get("news_results", []):
                results.append({
                    "Headline": item.get("title"),
                    "Source": item.get("source", {}).get("name"),
                    "Published": item.get("date", "N/A"),
                    "Excerpt": item.get("snippet"),
                    "Link": item.get("link")
                })
            return results
        except Exception as e:
            logger.error(f"Error in news search: {e}")
            return []

    def search_patents(self, query: str) -> list:
        url = "https://serpapi.com/search"
        params = {
            "engine": "google_patents",
            "q": query,
            "api_key": SERPAPI_KEY,
            "num": 10
        }
        try:
            response = requests.get(url, params=params)
            response.raise_for_status()
            data = response.json()
            results = []
            for item in data.get("organic_results", []):
                results.append({
                    "Headline": item.get("title"),
                    "Source": "Google Patents",
                    "Published": item.get("priority_date", "N/A"),
                    "Excerpt": item.get("snippet"),
                    "Link": item.get("pdf")
                })
            return results
        except Exception as e:
            logger.error(f"Error in patent search: {e}")
            return []

    def calculate_novelty_score(self, drug_name: str) -> dict:
            """
            Calculate a 'Novelty Score' based on search volume presence (proxy via result count).
            Lower results imply higher novelty.
            """
            try:
                # We reuse the search functions but query lightly
                # Note: This eats up API credits, so be careful.
                # For demo purposes, we will do one search for each.
                
                news_res = self.search_news(f'"{drug_name}" drug')
                patent_res = self.search_patents(f'"{drug_name}"')
                
                news_count = len(news_res)
                patent_count = len(patent_res)
                
                # Simple heuristic scoring (0-100)
                # Max 10 results returned -> if full 10, assume high activity
                
                hype_score = min(100, (news_count * 10))
                ip_density = min(100, (patent_count * 10))
                
                # Novelty is inverse of Hype + IP
                novelty_score = max(0, 100 - (hype_score * 0.6 + ip_density * 0.4))
                
                return {
                    "drug": drug_name,
                    "news_count_proxy": news_count,
                    "patent_count_proxy": patent_count,
                    "novelty_score": round(novelty_score, 1),
                    "hype_score": round(hype_score, 1),
                    "ip_density": round(ip_density, 1),
                    "status": "Hidden Gem" if novelty_score > 75 else ("Well Established" if novelty_score < 40 else "Emerging")
                }
                
            except Exception as e:
                logger.error(f"Error calculating novelty: {e}")
                return {
                    "drug": drug_name,
                    "novelty_score": 0,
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
