import json
from collections import defaultdict

path = "backend/data/gis/raw/modinagar_highways.json"

with open(path, encoding="utf-8") as f:
    data = json.load(f)

roads = [
    e for e in data["elements"]
    if e.get("tags", {}).get("ref") == "MDR148W"
]

# Endpoint -> way IDs
endpoint_map = defaultdict(list)

for e in roads:
    geom = e.get("geometry", [])
    if not geom:
        continue

    start = (geom[0]["lon"], geom[0]["lat"])
    end = (geom[-1]["lon"], geom[-1]["lat"])

    endpoint_map[start].append(e["id"])
    endpoint_map[end].append(e["id"])

print("\nMDR148W TOPOLOGY ANALYSIS\n")
print("Total ways:", len(roads))
print()

for e in roads:
    tags = e.get("tags", {})
    geom = e.get("geometry", [])

    start = (geom[0]["lon"], geom[0]["lat"])
    end = (geom[-1]["lon"], geom[-1]["lat"])

    connected = set(endpoint_map[start] + endpoint_map[end])
    connected.discard(e["id"])

    print(f"WAY {e['id']}")
    print(f"  Name       : {tags.get('name', '')}")
    print(f"  Points     : {len(geom)}")
    print(f"  Start      : {start}")
    print(f"  End        : {end}")
    print(f"  Connected  : {sorted(connected)}")
    print()

print("\nSHARED ENDPOINTS\n")

for point, ids in endpoint_map.items():
    if len(ids) > 1:
        print(point, "->", ids)
