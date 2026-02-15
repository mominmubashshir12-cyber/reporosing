from duckduckgo_search import DDGS
import json

print("Testing DuckDuckGo Search...")
try:
    results = list(DDGS().text("Metformin", max_results=5))
    print(f"Found {len(results)} results.")
    print(json.dumps(results[:1], indent=2))
except Exception as e:
    print(f"Error: {e}")
