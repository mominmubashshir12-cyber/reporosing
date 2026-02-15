try:
    from googlesearch import search
except ImportError as e:
    print(f"Import Error: {e}")
    exit(1)

print("Testing Google Search...")
try:
    # Perform a simple search
    query = "Metformin mechanism of action"
    results = search(query, num_results=5, advanced=True)
    
    print(f"Results for '{query}':\n")
    count = 0
    for result in results:
        count += 1
        print(f"{count}. {result.title}")
        print(f"   Link: {result.url}")
        print(f"   Description: {result.description}")
        print("-" * 30)
        if count >= 5:
            break
            
    if count == 0:
        print("No results found.")

except Exception as e:
    print(f"Search Failed: {e}")
