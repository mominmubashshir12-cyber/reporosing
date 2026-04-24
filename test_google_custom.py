import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from config import GOOGLE_API_KEY, GOOGLE_CSE_ID
import requests
from bs4 import BeautifulSoup
import urllib.parse
import time

def google_search(query, num_results=5):
    # Mimic a real browser
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
    }
    
    # Safe query encoding
    encoded_query = urllib.parse.quote_plus(query)
    url = f"https://www.google.com/search?q={encoded_query}&num={num_results+2}"
    
    print(f"Fetching: {url}")
    
    try:
        response = requests.get(url, headers=headers, timeout=10)
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            soup = BeautifulSoup(response.text, "html.parser")
            print(f"Page Title: {soup.title.string if soup.title else 'No Title'}")
            print(f"HTML Snippet: {response.text[:500]}")
            
            # Find search results (this selector is common but changes often)
            # Standard results usually in div.g
            results = []
            
            for g in soup.select("div.g"):
                # Title often in h3
                title_elem = g.select_one("h3")
                # Link in a['href']
                link_elem = g.select_one("a")
                # Snippet often in div.VwiC3b or generally after title
                
                if title_elem and link_elem:
                    title = title_elem.get_text()
                    link = link_elem['href']
                    
                    if link.startswith("/url?q="): # Clean indirect links if any
                        link = link.split("/url?q=")[1].split("&")[0]
                        
                    results.append({"title": title, "link": link})
                    
            return results
        else:
            print("Blocked or failed.")
            return []
            
    except Exception as e:
        print(f"Error: {e}")
        return []

if __name__ == "__main__":
    res = google_search("Metformin mechanism of action")
    print(f"Found {len(res)} results:")
    for r in res:
        print(r)
