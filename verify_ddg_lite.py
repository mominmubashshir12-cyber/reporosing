from duckduckgo_search import DDGS

print("Testing DuckDuckGo Search with backend='lite'...")

try:
    with DDGS() as ddgs:
        results = list(ddgs.text("Metformin", max_results=3, backend='lite'))
        
    print(f"Success! Found {len(results)} results.")
    if results:
        print(f"First Result: {results[0].get('title')}")
        print(f"Link: {results[0].get('href')}")
    else:
        print("Backend returned empty list.")

except Exception as e:
    print(f"Failed: {e}")
