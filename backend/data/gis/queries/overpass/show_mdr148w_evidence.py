import json

path = "backend/data/gis/raw/modinagar_highways.json"

with open(path, encoding="utf-8") as f:
    data = json.load(f)

roads = [
    e for e in data["elements"]
    if e.get("tags", {}).get("ref") == "MDR148W"
]

print("\nMDR148W DETAILED EVIDENCE\n")
print("Total ways:", len(roads))
print()

for e in roads:
    tags = e.get("tags", {})
    geom = e.get("geometry", [])

    start = [geom[0]["lon"], geom[0]["lat"]] if geom else None
    end = [geom[-1]["lon"], geom[-1]["lat"]] if geom else None

    print(f"ID       : {e['id']}")
    print(f"Name     : {tags.get('name', '')}")
    print(f"Highway  : {tags.get('highway', '')}")
    print(f"Oneway   : {tags.get('oneway', '')}")
    print(f"Bridge   : {tags.get('bridge', '')}")
    print(f"Points   : {len(geom)}")
    print(f"Start    : {start}")
    print(f"End      : {end}")
    print("-" * 70)
