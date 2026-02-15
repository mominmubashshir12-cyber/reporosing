from duckduckgo_search import DDGS
import inspect
import sys

with open("debug_output.txt", "w", encoding="utf-8") as f:
    f.write("Inspecting DDGS object...\n")
    try:
        ddgs = DDGS()
        f.write("Methods in DDGS:\n")
        f.write(str([m for m in dir(ddgs) if not m.startswith('_')]) + "\n")
        
        f.write("\nSignature of text method:\n")
        if hasattr(ddgs, 'text'):
            f.write(str(inspect.signature(ddgs.text)) + "\n")
        else:
            f.write("Default text method not found!\n")

        f.write("\nAttempting search with 'max_results=5':\n")
        try:
            res = list(ddgs.text("Metformin", max_results=5))
            f.write(f"Result count: {len(res)}\n")
        except Exception as e:
            f.write(f"Failed with max_results: {e}\n")

        f.write("\nAttempting search with 'max_results' skipped:\n")
        try:
            res = list(ddgs.text("Metformin"))
            f.write(f"Result count with default: {len(res)}\n")
            if res:
                 f.write(str(res[0]) + "\n")
        except Exception as e:
            f.write(f"Failed with default: {e}\n")

    except Exception as e:
        f.write(f"General Error: {e}\n")
