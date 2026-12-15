import json

path = "backend/data/gis/raw/modinagar_highways.json"

with open(path, encoding="utf-8") as f:
    data = json.load(f)

matches = []

keywords = [
    "niwari",
    "modinagar-niwari",
    "modinagar niwari",
]

for e in data["elements"]:
    tags = e.get("tags", {})

    text = " ".join(
        str(tags.get(k, ""))
        for k in [
            "name",
            "official_name",
            "alt_name",
            "ref",
            "destination",
            "description"
        ]
    ).lower()

    if any(k in text for k in keywords):
        matches.append(e)

print("\nNIWARI-RELATED OSM CANDIDATES")
print("Total:", len(matches))
print()

for e in matches:
    tags = e.get("tags", {})
    geom = e.get("geometry", [])

    print("ID:", e["id"])
    print("name:", tags.get("name", ""))
    print("official_name:", tags.get("official_name", ""))
    print("alt_name:", tags.get("alt_name", ""))
    print("ref:", tags.get("ref", ""))
    print("destination:", tags.get("destination", ""))
    print("description:", tags.get("description", ""))
    print("highway:", tags.get("highway", ""))
    print("points:", len(geom))
    print("-" * 70)
