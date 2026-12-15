import sys

sys.path.insert(0, "backend")

from app.services.local_gis_road_provider import local_gis_road_provider


tests = [
    {
        "name": "Niwari Road test",
        "latitude": 28.8385,
        "longitude": 77.5800,
    },
    {
        "name": "Modinagar-Niwari test",
        "latitude": 28.7380,
        "longitude": 77.7780,
    },
]


for test in tests:
    result = local_gis_road_provider.nearest_road(
        latitude=test["latitude"],
        longitude=test["longitude"],
        max_distance_m=1000,
    )

    print("\nTEST:", test["name"])
    print("GPS:", test["latitude"], test["longitude"])
    print("RESULT:", result)
