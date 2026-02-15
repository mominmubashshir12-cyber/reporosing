from duckduckgo_search import DDGS
import json

print("Testing DuckDuckGo Search Backends...")

def test_backend(backend_name):
    print(f"\n--- Testing Backend: {backend_name} ---")
    try:
        with DDGS() as ddgs:
            results = list(ddgs.text("Metformin", max_results=3, backend=backend_name))
            print(f"Success! Found {len(results)} results.")
            if results:
                print(f"First title: {results[0].get('title')}")
            return True
    except Exception as e:
        print(f"Failed: {e}")
        return False

backends = ["api", "html", "lite"]
for b in backends:
    test_backend(b)
