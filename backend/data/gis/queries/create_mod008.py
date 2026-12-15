import json
from pathlib import Path
from shapely.geometry import LineString, mapping

src = Path("backend/data/gis/raw/modinagar_highways.json")
out = Path("backend/data/gis/processed/MOD-008_Niwari_Road_reference.geojson")

d = json.loads(src.read_text(encoding="utf-8"))

ids = [1063809079, 1063809080]
elements = {e["id"]: e for e in d["elements"]}

coords = []
for i in ids:
    coords.extend(
        [(p["lon"], p["lat"]) for p in elements[i]["geometry"]]
    )

feature = {
    "type": "Feature",
    "properties": {
        "road_id": "MOD-008",
        "road_name": "Niwari Road",
        "official_ref": "MDR-148W",
        "source": "OpenStreetMap",
        "geometry_status": "PENDING_OFFICIAL_GEOMETRY_VERIFICATION",
        "geometry_verified": False,
        "auto_route_allowed": False,
        "osm_way_ids": ",".join(map(str, ids))
    },
    "geometry": mapping(LineString(coords))
}

out.write_text(json.dumps(feature, indent=2), encoding="utf-8")

print("CREATED")
print("File:", out)
print("Points:", len(coords))
print("Start:", coords[0])
print("End:", coords[-1])
