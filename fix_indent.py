"""Fix indentation in app.py - remove extra 4 spaces from lines 232-560"""
import re

with open('c:/Users/USER/drug_repurposing_ai/app/app.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

#  Fix lines in the tab sections (from # Export buttons onwards)
fixed_lines = []
fixing_mode = False
for i, line in enumerate(lines, start=1):
    # Start fixing after "# Export buttons" line (around line 233)
    if i >= 233 and i <= 560:
        # Remove 4 spaces from the beginning if line starts with spaces
        if line.startswith('            '):  # 12 spaces
            fixed_lines.append(line[4:])  # Remove 4 spaces
        elif line.startswith('        '):  # 8 spaces
            fixed_lines.append(line[4:])  # Remove 4 spaces
        else:
            fixed_lines.append(line)
    else:
        fixed_lines.append(line)

with open('c:/Users/USER/drug_repurposing_ai/app/app.py', 'w', encoding='utf-8') as f:
    f.writelines(fixed_lines)

print("Indentation fixed!")
