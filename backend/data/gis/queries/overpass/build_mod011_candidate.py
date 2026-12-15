import json
from pathlib import Path
from shapely.geometry import LineString, mapping

SOURCE = Path("backend/data/gis/raw/modinagar_highways.json")
OUTPUT = Path("backend/data/gis/processed/MOD-011_MDR148W_candidate.geojson")

MAIN_WAYS = {
    87243623,
    1060410372,
    1472111554,
    1472111555,
    1060410371,
}

with open(SOURCE, encoding="utf-8") as f:
    data = json.load(f)

features = []

for e in data["elements"]:
    if e["id"] not in MAIN_WAYS:
        continue

    geom = e.get("geometry", [])
    coords = [(p["lon"], p["lat"]) for p in geom]

    if len(coords) < 2:
        continue

    line = LineString(coords)
    tags = e.get("tags", {})

    features.append({
        "type": "Feature",
        "properties": {
            "osm_way_id": e["id"],
            "road_id": "MOD-011",
            "canonical_road_id": "MOD-011",
            "road_name": "Modinagar-Niwari Road",
            "osm_ref": tags.get("ref"),
            "osm_name": tags.get("name"),
            "highway": tags.get("highway"),
            "bridge": tags.get("bridge"),
            "geometry_verified": False,
            "candidate_status": "CANDIDATE_ONLY",
            "source": "OpenStreetMap Overpass",
        },
        "geometry": mapping(line),
    })

geojson = {
    "type": "FeatureCollection",
    "name": "MOD-011_MDR148W_candidate",
    "features": features,
}

OUTPUT.parent.mkdir(parents=True, exist_ok=True)

with open(OUTPUT, "w", encoding="utf-8") as f:
    json.dump(geojson, f, indent=2)

print("Created:", OUTPUT)
print("Features:", len(features))
print("Way IDs:", sorted(MAIN_WAYS))
print("Status: CANDIDATE_ONLY")
print("geometry_verified: False")
