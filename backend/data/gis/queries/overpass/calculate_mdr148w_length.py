import json
from pyproj import Geod
from shapely.geometry import LineString

path = "backend/data/gis/raw/modinagar_highways.json"

with open(path, encoding="utf-8") as f:
    data = json.load(f)

geod = Geod(ellps="WGS84")

roads = [
    e for e in data["elements"]
    if e.get("tags", {}).get("highway")
    and e.get("tags", {}).get("ref", "").upper() == "MDR148W"
]

print("\nMDR148W OSM LENGTH ANALYSIS")
print("=" * 80)

total = 0

for e in sorted(roads, key=lambda x: x["id"]):
    geom = e.get("geometry", [])

    coords = [(p["lon"], p["lat"]) for p in geom]

    length = 0

    for a, b in zip(coords, coords[1:]):
        _, _, d = geod.inv(a[0], a[1], b[0], b[1])
        length += d

    total += length

    tags = e.get("tags", {})

    print(
        f"{e['id']} | "
        f"{tags.get('name','')} | "
        f"{length/1000:.3f} km"
    )

print("=" * 80)
print(f"TOTAL OSM MDR148W LENGTH: {total/1000:.3f} km")
print("OFFICIAL TENDER SECTION: 11.375 km")
print(f"DIFFERENCE: {(total/1000)-11.375:.3f} km")
