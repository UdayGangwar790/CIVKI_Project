from pathlib import Path
import re

p = Path("backend/data/gis/raw/mdr148w_official_tender.html")
t = p.read_text(encoding="utf-8", errors="ignore")

patterns = [
    r'(?i)[^"\']*Tendernotice_1\.pdf[^"\']*',
    r'(?i)[^"\']*NIT[^"\']*',
    r'(?i)[^"\']*document[^"\']*download[^"\']*',
    r'(?i)[^"\']*download[^"\']*document[^"\']*'
]

for pattern in patterns:
    print("\nPATTERN:", pattern)
    found = re.findall(pattern, t)
    for x in found[:20]:
        print(x[:1000])
