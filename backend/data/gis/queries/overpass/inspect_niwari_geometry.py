import json
from shapely.geometry import LineString

path = "backend/data/gis/raw/modinagar_highways.json"

with open(path, encoding="utf-8") as f:
    data = json.load(f)

target_ids = {1063809079, 1063809080}

targets = [
    e for e in data["elements"]
    if e["id"] in target_ids
]

print("\nNIWARI ROAD TARGET GEOMETRY\n")

for e in targets:
    geom = e["geometry"]
    coords = [(p["lon"], p["lat"]) for p in geom]

    line = LineString(coords)

    print("OSM ID:", e["id"])
    print("Length:", round(line.length, 6), "degrees")
    print("Start :", coords[0])
    print("End   :", coords[-1])
    print()

print("TARGET ENDPOINTS")

for e in targets:
    geom = e["geometry"]
    print(e["id"], "START:", geom[0])
    print(e["id"], "END  :", geom[-1])
