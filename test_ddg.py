from duckduckgo_search import DDGS
import json

print("Testing DuckDuckGo Search...")
try:
    results = DDGS().text("Metformin diabetes", max_results=3)
    print(json.dumps(results, indent=2))
    print("SUCCESS: Fetched data from DDG.")
except Exception as e:
    print(f"FAILURE: {e}")
