import json
from pathlib import Path

import pandas as pd

ROOT = Path("backend/data/gis")

inventory = pd.read_csv(
    ROOT / "queries/road_gis_candidate_inventory.csv"
)

review = pd.read_csv(
    ROOT / "reports/road_osm_candidate_review.csv"
)

strong_roads = [
    "MOD-008",
    "MOD-009",
    "MOD-010",
    "MOD-011",
    "MUR-017",
]

review = review[
    review["road_id"].isin(strong_roads)
    & (review["bucket"] == "STRONG")
]

osm_files = {
    "MOD": ROOT / "raw/modinagar_highways.json",
    "MUR": ROOT / "raw/muradnagar_bbox_highways.json",
}

features = []

for prefix, path in osm_files.items():

    data = json.loads(
        path.read_text(encoding="utf-8")
    )

    for element in data.get("elements", []):

        if element.get("type") != "way":
            continue

        osm_id = element.get("id")

        matches = review[
            review["osm_id"] == osm_id
        ]

        if matches.empty:
            continue

        geometry = element.get("geometry", [])

        if len(geometry) < 2:
            continue

        coordinates = [
            [point["lon"], point["lat"]]
            for point in geometry
            if "lon" in point and "lat" in point
        ]

        if len(coordinates) < 2:
            continue

        for _, match in matches.iterrows():

            features.append({
                "type": "Feature",
                "properties": {
                    "road_id": match["road_id"],
                    "authority_road_name": match[
                        "authority_road_name"
                    ],
                    "osm_id": osm_id,
                    "osm_name": element.get(
                        "tags", {}
                    ).get("name", ""),
                    "osm_highway": element.get(
                        "tags", {}
                    ).get("highway", ""),
                    "osm_ref": element.get(
                        "tags", {}
                    ).get("ref", ""),
                    "match_score": match["match_score"],
                },
                "geometry": {
                    "type": "LineString",
                    "coordinates": coordinates,
                },
            })

output = {
    "type": "FeatureCollection",
    "features": features,
}

out = ROOT / "reports/strong_road_geometry_candidates.geojson"

out.write_text(
    json.dumps(output, ensure_ascii=False),
    encoding="utf-8"
)

print("Strong authority roads:", len(strong_roads))
print("Geometry features:", len(features))
print("Saved:", out)