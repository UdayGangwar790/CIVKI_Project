import json
from collections import defaultdict

path = "backend/data/gis/reports/strong_road_geometry_candidates_dedup.geojson"

with open(path, "r", encoding="utf-8") as f:
    data = json.load(f)

groups = defaultdict(list)

for feature in data["features"]:
    road_id = feature["properties"]["road_id"]
    coords = feature["geometry"]["coordinates"]
    groups[road_id].append(coords)

print("Road geometry endpoints:")

for road_id in sorted(groups):
    segments = groups[road_id]

    print(f"\n{road_id}: {len(segments)} segments")

    for i, segment in enumerate(segments, 1):
        print(
            f"  {i}: "
            f"start={segment[0]} "
            f"end={segment[-1]}"
        )