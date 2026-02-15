from duckduckgo_search import DDGS
import json

try:
    print("Searching for 'Aspirin'...")
    ddgs = DDGS()
    # Test text search
    results_text = list(ddgs.text("Aspirin", max_results=1))
    print("\n--- Raw Keys (Text Search) ---")
    if results_text:
        print(json.dumps(results_text[0], indent=2))
    else:
        print("No text results found.")

    # Test news search
    results_news = list(ddgs.news("Aspirin", max_results=1))
    print("\n--- Raw Keys (News Search) ---")
    if results_news:
        print(json.dumps(results_news[0], indent=2))
    else:
        print("No news results found.")

except Exception as e:
    print(f"Error: {e}")
