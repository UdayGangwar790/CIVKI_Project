import json
from collections import defaultdict

FILE = "backend/data/gis/raw/modinagar_highways.json"

with open(FILE, encoding="utf-8") as f:
    data = json.load(f)

ways = [
    e for e in data["elements"]
    if e.get("tags", {}).get("ref") == "MDR148W"
    and e.get("geometry")
]

def point(p):
    return (round(p["lon"], 7), round(p["lat"], 7))

segments = []

for e in ways:
    geom = e["geometry"]
    start = point(geom[0])
    end = point(geom[-1])

    segments.append({
        "id": e["id"],
        "name": e.get("tags", {}).get("name"),
        "start": start,
        "end": end
    })

endpoint_map = defaultdict(list)

for s in segments:
    endpoint_map[s["start"]].append(s["id"])
    endpoint_map[s["end"]].append(s["id"])

print()
print("MDR148W CONNECTIVITY")
print("=" * 80)
print("Total segments:", len(segments))
print()

for s in segments:
    connected = set(endpoint_map[s["start"]] + endpoint_map[s["end"]])
    connected.discard(s["id"])

    print(
        f"WAY {s['id']} | "
        f"name={s['name']} | "
        f"start={s['start']} | "
        f"end={s['end']}"
    )
    print("  CONNECTED TO:", sorted(connected))
    print()

print("=" * 80)
print("ENDPOINT DEGREE")
print("=" * 80)

for endpoint, ids in sorted(endpoint_map.items()):
    print(endpoint, "->", sorted(ids))
