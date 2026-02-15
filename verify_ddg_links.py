from duckduckgo_search import DDGS

try:
    print("Searching for 'Aspirin' news...")
    ddgs = DDGS()
    results = list(ddgs.news("Aspirin", max_results=3))
    
    print(f"Found {len(results)} results.")
    for i, res in enumerate(results):
        print(f"Result {i+1}:")
        print(f"  Title: {res.get('title')}")
        print(f"  Link: {res.get('url', res.get('href', 'NO_LINK_FOUND'))}")
        print(f"  Source: {res.get('source')}")
        print("-" * 20)
        
except Exception as e:
    print(f"Error: {e}")
