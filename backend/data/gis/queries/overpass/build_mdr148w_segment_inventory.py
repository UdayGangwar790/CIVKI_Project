import json
import pandas as pd
from collections import defaultdict
from shapely.geometry import LineString
from pyproj import Transformer

OSM_FILE = "backend/data/gis/raw/modinagar_highways.json"
OUT_FILE = "backend/data/gis/reports/mdr148w_segment_inventory.csv"

with open(OSM_FILE, encoding="utf-8") as f:
    data = json.load(f)

ways = [
    e for e in data["elements"]
    if e.get("tags", {}).get("ref") == "MDR148W"
    and e.get("geometry")
]

transformer = Transformer.from_crs(
    "EPSG:4326", "EPSG:32644", always_xy=True
)

def pt(p):
    return (round(p["lon"], 7), round(p["lat"], 7))

segments = []
endpoint_map = defaultdict(list)

for e in ways:
    geom = e["geometry"]

    coords = [(p["lon"], p["lat"]) for p in geom]
    line = LineString(coords)

    projected = [
        transformer.transform(x, y)
        for x, y in coords
    ]

    length_m = LineString(projected).length

    start = pt(geom[0])
    end = pt(geom[-1])

    tags = e.get("tags", {})

    record = {
        "osm_id": e["id"],
        "name": tags.get("name"),
        "highway": tags.get("highway"),
        "ref": tags.get("ref"),
        "start_lon": start[0],
        "start_lat": start[1],
        "end_lon": end[0],
        "end_lat": end[1],
        "length_m": round(length_m, 1),
    }

    segments.append(record)

    endpoint_map[start].append(e["id"])
    endpoint_map[end].append(e["id"])

for r in segments:
    start = (r["start_lon"], r["start_lat"])
    end = (r["end_lon"], r["end_lat"])

    connected = set(
        endpoint_map[start] + endpoint_map[end]
    )
    connected.discard(r["osm_id"])

    r["connected_osm_ids"] = ",".join(
        str(x) for x in sorted(connected)
    )

    name = (r["name"] or "").lower()

    if "niwari" in name:
        r["authority_candidates"] = "MOD-008;MOD-011"
    elif "hapur" in name:
        r["authority_candidates"] = "MOD-009"
    else:
        r["authority_candidates"] = "MOD-008;MOD-009;MOD-011"

df = pd.DataFrame(segments)

df = df.sort_values(
    by=["name", "osm_id"],
    na_position="last"
)

df.to_csv(
    OUT_FILE,
    index=False,
    encoding="utf-8-sig"
)

print("Created:", OUT_FILE)
print("Total MDR148W segments:", len(df))
print()
print(df[
    [
        "osm_id",
        "name",
        "length_m",
        "authority_candidates"
    ]
].to_string(index=False))
