import json
import math

INPUT = "backend/data/gis/raw/modinagar_highways.json"

def distance_m(p, q):
    lat1 = p["lat"]
    lon1 = p["lon"]
    lat2 = q["lat"]
    lon2 = q["lon"]

    lat_avg = math.radians((lat1 + lat2) / 2)

    dx = (lon2 - lon1) * 111320 * math.cos(lat_avg)
    dy = (lat2 - lat1) * 111320

    return math.hypot(dx, dy)


with open(INPUT, "r", encoding="utf-8") as f:
    data = json.load(f)

ways = [
    e for e in data["elements"]
    if e.get("tags", {}).get("name", "").lower() == "meerut road"
    and e.get("tags", {}).get("ref") == "NH34"
]

print()
print("MOD-010 / NH34 NEAREST-WAY ANALYSIS")
print("=" * 70)
print(f"Total ways: {len(ways)}")
print()

for way in ways:
    best_way = None
    best_distance = float("inf")

    for other in ways:
        if other["id"] == way["id"]:
            continue

        for p in way["geometry"]:
            for q in other["geometry"]:
                d = distance_m(p, q)

                if d < best_distance:
                    best_distance = d
                    best_way = other["id"]

    print(
        f"{way['id']} | nearest={best_way} | "
        f"distance={best_distance:.1f} m"
    )

print()
print("Analysis complete.")
