import os

file_path = 'app/app.py'
with open(file_path, 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Find the start of the main logic
start_line_index = -1
for i, line in enumerate(lines):
    if "init_auth()" in line and not line.strip().startswith("def") and not line.strip().startswith("from"):
         # Verify context by checking previous line
         if i > 0 and "# Initialize Session State" in lines[i-1]:
             start_line_index = i
             break

if start_line_index == -1:
    print("Could not find start index for init_auth()")
    # Fallback search for specific comment
    for i, line in enumerate(lines):
        if "# Main App Logic" in line:
             start_line_index = i + 2 # Skip comment and Init Session State comment
             break

if start_line_index == -1 or start_line_index >= len(lines):
    print("FAILED: Could not find split point.")
    exit(1)

print(f"Split point found at line {start_line_index+1}")

header = lines[:start_line_index]
body = lines[start_line_index:]

new_content = []
new_content.extend(header)
new_content.append("\ndef main():\n")

for line in body:
    # Handle empty lines - still indent them or leave empty? 
    # Python doesn't care about indentation of empty lines, but good practice to leave them empty or indent.
    # If line is just newline, leave as is? No, inside function it's fine.
    if line.strip() == "":
        new_content.append(line)
    else:
        new_content.append("    " + line)

new_content.append("\nif __name__ == \"__main__\":\n    main()\n")

with open(file_path, 'w', encoding='utf-8') as f:
    f.writelines(new_content)

print("Refactoring complete.")
