import re
with open('dashboard.py','r',encoding='utf-8') as f:
    lines = f.readlines()
for i, line in enumerate(lines, 1):
    stripped = line.strip()
    if ('"id"' in stripped or "'id'" in stripped) and ('groupby' in stripped or '.agg(' in stripped or 'df[' in stripped):
        print(f'Line {i}: {stripped}')
