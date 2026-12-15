import json
import re
import unicodedata
from pathlib import Path
from difflib import SequenceMatcher

import pandas as pd

ROOT = Path("backend/data/gis")

inventory = pd.read_csv(
    ROOT / "queries/road_gis_candidate_inventory.csv"
)

files = {
    "MOD": ROOT / "raw/modinagar_highways.json",
    "MUR": ROOT / "raw/muradnagar_bbox_highways.json",
}


def norm(value):
    if pd.isna(value):
        return ""
    s = str(value)
    s = unicodedata.normalize("NFKD", s)
    s = s.encode("ascii", "ignore").decode().lower()
    s = re.sub(r"\s+", " ", s)
    s = re.sub(r"[^a-z0-9 ]+", " ", s)
    return s.strip()


def tokens(value):
    stop = {
        "road", "roads", "via", "to", "the",
        "main", "local", "internal", "cc",
        "ward", "area", "assembly", "block",
        "package", "side"
    }

    return {
        x for x in norm(value).split()
        if len(x) > 1 and x not in stop
    }


osm_rows = []

for prefix, path in files.items():
    data = json.loads(path.read_text(encoding="utf-8"))

    for element in data.get("elements", []):
        if element.get("type") != "way":
            continue

        tags = element.get("tags", {})
        name = tags.get("name", "")

        if not name:
            continue

        osm_rows.append({
            "city_prefix": prefix,
            "osm_id": element.get("id"),
            "osm_name": name,
            "osm_name_norm": norm(name),
            "osm_highway": tags.get("highway", ""),
            "osm_ref": tags.get("ref", ""),
            "geometry_points": len(element.get("geometry", [])),
        })


osm = pd.DataFrame(osm_rows)

results = []

for _, record in inventory.iterrows():

    road_id = str(record.get("road_id", ""))
    prefix = road_id.split("-")[0]

    road_name = record.get("road_name", "")
    normalized_name = record.get(
        "normalized_road_name",
        road_name
    )

    target = norm(normalized_name)
    target_tokens = tokens(normalized_name)

    candidates = osm[osm["city_prefix"] == prefix]

    for _, road in candidates.iterrows():

        osm_name = road["osm_name_norm"]
        osm_tokens = tokens(road["osm_name"])

        if not target or not osm_name:
            continue

        sequence_score = SequenceMatcher(
            None,
            target,
            osm_name
        ).ratio()

        if target_tokens and osm_tokens:
            token_overlap = len(
                target_tokens & osm_tokens
            ) / max(
                1,
                len(target_tokens | osm_tokens)
            )
        else:
            token_overlap = 0.0

        contains_match = (
            1.0
            if target in osm_name or osm_name in target
            else 0.0
        )

        ref_match = (
            1.0
            if norm(record.get("road_name", ""))
            == norm(road.get("osm_ref", ""))
            and road.get("osm_ref", "")
            else 0.0
        )

        score = max(
            sequence_score,
            token_overlap,
            contains_match,
            ref_match
        )

        if score >= 0.45:
            results.append({
                "road_id": road_id,
                "authority_road_name": road_name,
                "normalized_road_name": normalized_name,
                "osm_id": road["osm_id"],
                "osm_name": road["osm_name"],
                "osm_highway": road["osm_highway"],
                "osm_ref": road["osm_ref"],
                "match_score": round(score, 3),
                "sequence_score": round(sequence_score, 3),
                "token_overlap": round(token_overlap, 3),
                "contains_match": bool(contains_match),
                "ref_match": bool(ref_match),
                "geometry_points": road["geometry_points"],
            })


result = pd.DataFrame(results)

output = ROOT / "reports/road_osm_candidate_matches.csv"

result.to_csv(
    output,
    index=False,
    encoding="utf-8-sig"
)

print("Authority records:", len(inventory))
print("OSM named roads:", len(osm))
print("Candidate rows:", len(result))

if not result.empty:
    print(
        "Roads with candidates:",
        result["road_id"].nunique()
    )

print("Saved:", output)