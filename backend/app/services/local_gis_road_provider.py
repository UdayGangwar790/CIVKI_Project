from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any


GIS_DIR = Path(__file__).resolve().parents[2] / "data" / "gis" / "processed"

GEOJSON_FILES = [
    GIS_DIR / "MOD-008_Niwari_Road_reference.geojson",
    GIS_DIR / "MOD-009_MDR-148W_main_corridor.geojson",
    GIS_DIR / "MOD-011_MDR148W_candidate.geojson",
]


def _haversine_m(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    radius_m = 6_371_000.0

    p1 = math.radians(lat1)
    p2 = math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)

    a = (
        math.sin(dp / 2) ** 2
        + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    )

    return 2 * radius_m * math.asin(math.sqrt(a))


class LocalGISRoadProvider:
    def __init__(self) -> None:
        self.features: list[dict[str, Any]] = []
        self._load()

    def _load(self) -> None:
        for path in GEOJSON_FILES:
            if not path.exists():
                continue

            try:
                data = json.loads(path.read_text(encoding="utf-8"))
            except Exception:
                continue

            if data.get("type") == "Feature":
                source_features = [data]

            elif data.get("type") == "FeatureCollection":
                source_features = data.get("features") or []

            else:
                continue

            for feature in source_features:
                geometry = feature.get("geometry") or {}
                coordinates = geometry.get("coordinates") or []

                if geometry.get("type") != "LineString":
                    continue

                if len(coordinates) < 2:
                    continue

                self.features.append(
                    {
                        "properties": feature.get("properties") or {},
                        "coordinates": coordinates,
                        "file": path.name,
                    }
                )

    def nearest_road(
        self,
        *,
        latitude: float,
        longitude: float,
        max_distance_m: float = 1000.0,
    ) -> dict[str, Any] | None:

        best: dict[str, Any] | None = None

        for feature in self.features:
            properties = feature["properties"]

            for coordinate in feature["coordinates"]:
                if len(coordinate) < 2:
                    continue

                lon, lat = coordinate[0], coordinate[1]

                distance_m = _haversine_m(
                    latitude,
                    longitude,
                    lat,
                    lon,
                )

                if best is None or distance_m < best["distance_m"]:
                    best = {
                        "road_id": properties.get("road_id")
                        or properties.get("canonical_road_id"),
                        "road_name": properties.get("road_name"),
                        "official_ref": properties.get("official_ref")
                        or properties.get("osm_ref"),
                        "geometry_status": properties.get("geometry_status")
                        or properties.get("candidate_status"),
                        "geometry_verified": properties.get(
                            "geometry_verified",
                            False,
                        ),
                        "auto_route_allowed": properties.get(
                            "auto_route_allowed",
                            False,
                        ),
                        "distance_m": round(distance_m, 2),
                        "source": "CVKI local GIS reference geometry",
                        "source_file": feature["file"],
                    }

        if best is None:
            return None

        if best["distance_m"] > max_distance_m:
            return None

        return best


local_gis_road_provider = LocalGISRoadProvider()
