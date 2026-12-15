import json
from pyproj import Geod

path = "backend/data/gis/processed/MOD-011_MDR148W_candidate.geojson"

with open(path, encoding="utf-8") as f:
    data = json.load(f)

geod = Geod(ellps="WGS84")

total = 0.0

print("\nMOD-011 CANDIDATE GEOMETRY LENGTH\n")

for feature in data["features"]:
    coords = feature["geometry"]["coordinates"]
    way_id = feature["properties"]["osm_way_id"]

    lons = [p[0] for p in coords]
    lats = [p[1] for p in coords]

    length_m = geod.line_length(lons, lats)
    length_km = length_m / 1000

    total += length_m

    print(f"OSM {way_id}: {length_km:.3f} km")

print("-" * 50)
print(f"TOTAL: {total / 1000:.3f} km")
