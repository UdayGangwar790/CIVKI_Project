import json
from pyproj import Geod

path = "backend/data/gis/raw/modinagar_highways.json"

with open(path, encoding="utf-8") as f:
    data = json.load(f)

geod = Geod(ellps="WGS84")

targets = {
    1063809079,
    1063809080,
    1063812018,
    1063812020,
    1306490891,
    1306490892
}

print("\nNAMED MDR148W SEGMENTS")
print("=" * 90)

for e in sorted(data["elements"], key=lambda x: x["id"]):
    if e["id"] not in targets:
        continue

    tags = e.get("tags", {})
    geom = e.get("geometry", [])

    length = 0

    for a, b in zip(geom, geom[1:]):
        _, _, d = geod.inv(
            a["lon"], a["lat"],
            b["lon"], b["lat"]
        )
        length += d

    print(f"\nID       : {e['id']}")
    print(f"NAME     : {tags.get('name','')}")
    print(f"REF      : {tags.get('ref','')}")
    print(f"HIGHWAY  : {tags.get('highway','')}")
    print(f"LENGTH   : {length:.1f} m")
    print(f"START    : ({geom[0]['lon']}, {geom[0]['lat']})")
    print(f"END      : ({geom[-1]['lon']}, {geom[-1]['lat']})")

print("\n" + "=" * 90)
