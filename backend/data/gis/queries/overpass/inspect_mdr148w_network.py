import json
from collections import defaultdict

path = "backend/data/gis/raw/modinagar_highways.json"

with open(path, encoding="utf-8") as f:
    data = json.load(f)

roads = [
    e for e in data["elements"]
    if e.get("tags", {}).get("highway")
    and e.get("tags", {}).get("ref", "").upper() == "MDR148W"
]

print("\nMDR148W COMPLETE OSM NETWORK")
print("Total ways:", len(roads))
print("=" * 80)

for e in sorted(roads, key=lambda x: x["id"]):
    tags = e.get("tags", {})
    geom = e.get("geometry", [])

    if not geom:
        continue

    start = (geom[0]["lon"], geom[0]["lat"])
    end = (geom[-1]["lon"], geom[-1]["lat"])

    print(
        f"ID={e['id']} | "
        f"name={tags.get('name','')} | "
        f"highway={tags.get('highway','')} | "
        f"points={len(geom)}"
    )
    print(f"  START={start}")
    print(f"  END  ={end}")

print("\n" + "=" * 80)
print("CONNECTED ENDPOINTS")
print("=" * 80)

endpoint_map = defaultdict(list)

for e in roads:
    geom = e.get("geometry", [])
    if not geom:
        continue

    start = (geom[0]["lon"], geom[0]["lat"])
    end = (geom[-1]["lon"], geom[-1]["lat"])

    endpoint_map[start].append(e["id"])
    endpoint_map[end].append(e["id"])

for point, ids in endpoint_map.items():
    if len(ids) > 1:
        print(point, "->", ids)

print("\nDone.")
