import json
from shapely.geometry import LineString
from shapely.ops import unary_union

path = "backend/data/gis/raw/modinagar_highways.json"

with open(path, encoding="utf-8") as f:
    data = json.load(f)

roads = [
    e for e in data["elements"]
    if e.get("tags", {}).get("highway")
    and e.get("tags", {}).get("ref", "").upper() == "MDR148W"
]

named_ids = {
    1063809079, 1063809080,
    1063812018, 1063812020,
    1306490891, 1306490892
}

named = []
unnamed = []

for e in roads:
    geom = e.get("geometry", [])
    if len(geom) < 2:
        continue

    line = LineString([(p["lon"], p["lat"]) for p in geom])

    if e["id"] in named_ids:
        named.append((e, line))
    else:
        unnamed.append((e, line))

print("\nNAMED ? UNNAMED MDR148W SPATIAL CHECK")
print("=" * 90)

for ne, nl in named:
    print(f"\nNAMED: {ne['id']} | {ne.get('tags',{}).get('name','')}")

    found = False

    for ue, ul in unnamed:
        # Coordinate-space diagnostic only.
        distance = nl.distance(ul)

        if distance < 0.0005:
            print(
                f"  nearby -> {ue['id']} | "
                f"distance={distance:.8f} degrees"
            )
            found = True

    if not found:
        print("  No unnamed MDR148W way within 0.0005 degrees.")

print("\nDone.")
