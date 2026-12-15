from pathlib import Path
import re

path = Path("backend/data/gis/raw/mdr148w_official_tender.html")
text = path.read_text(encoding="utf-8", errors="ignore")

matches = re.findall(r'href=["\']([^"\']+)', text, re.I)

for url in matches:
    if "Tendernotice_1.pdf" in url:
        print("NIT PDF LINK:")
        print(url)
