from pathlib import Path
import re

path = Path("backend/data/gis/raw/mdr148w_official_tender.html")
text = path.read_text(encoding="utf-8", errors="ignore")

for line in text.splitlines():
    low = line.lower()
    if (
        ".pdf" in low
        or "tendernotice" in low
        or "nit" in low
        or "document" in low
    ):
        clean = re.sub(r"<[^>]+>", " ", line)
        clean = re.sub(r"\s+", " ", clean).strip()
        if clean:
            print(clean[:1000])
