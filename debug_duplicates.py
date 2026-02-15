
try:
    with open('app/app.py', 'r', encoding='utf-8') as f:
        lines = f.readlines()
    
    with open('duplicates.txt', 'w', encoding='utf-8') as out:
        for i, line in enumerate(lines):
            if 'st.text_input' in line:
                out.write(f"Line {i+1}: {line.strip()}\n")
    print("Done writing to duplicates.txt")
except Exception as e:
    print(f"Error: {e}")
