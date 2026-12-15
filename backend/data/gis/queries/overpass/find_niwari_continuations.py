import json
from math import radians, sin, cos, sqrt, atan2

path = "backend/data/gis/raw/modinagar_highways.json"

with open(path, encoding="utf-8") as f:
    data = json.load(f)

target_ids = {1063809079, 1063809080}

targets = [
    e for e in data["elements"]
    if e["id"] in target_ids
]

# All MDR148W ways
roads = [
    e for e in data["elements"]
    if e.get("tags", {}).get("ref") == "MDR148W"
]

def distance_m(lat1, lon1, lat2, lon2):
    R = 6371000
    p1 = radians(lat1)
    p2 = radians(lat2)
    dp = radians(lat2 - lat1)
    dl = radians(lon2 - lon1)

    a = sin(dp/2)**2 + cos(p1) * cos(p2) * sin(dl/2)**2
    return 2 * R * atan2(sqrt(a), sqrt(1-a))

endpoints = []

for e in targets:
    g = e["geometry"]
    endpoints.append(
        (e["id"], "START", g[0]["lat"], g[0]["lon"])
    )
    endpoints.append(
        (e["id"], "END", g[-1]["lat"], g[-1]["lon"])
    )

print("\nNIWARI ROAD ENDPOINT NEIGHBOURS\n")

for tid, label, lat, lon in endpoints:

    print(f"TARGET {tid} {label}: ({lon}, {lat})")

    nearby = []

    for e in roads:
        if e["id"] in target_ids:
            continue

        g = e.get("geometry", [])

        if not g:
            continue

        min_dist = min(
            distance_m(
                lat,
                lon,
                p["lat"],
                p["lon"]
            )
            for p in g
        )

        if min_dist <= 100:
            nearby.append(
                (
                    min_dist,
                    e["id"],
                    e.get("tags", {}).get("name", ""),
                    e.get("tags", {}).get("ref", "")
                )
            )

    nearby.sort()

    for dist, eid, name, ref in nearby[:15]:
        print(
            f"  {dist:7.2f} m | "
            f"ID={eid} | "
            f"name={name} | "
            f"ref={ref}"
        )

    print("-" * 70)
