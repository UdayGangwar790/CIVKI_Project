import sys

sys.path.insert(0, "backend")

from app.services.geocoding_provider import (
    geocoding_service,
    RawGeocodingResponse,
)


def fake_reverse_geocode(latitude, longitude, accuracy_m=None):
    return RawGeocodingResponse(
        display_name="Test location",
        road=None,
        area="Niwari",
        locality="Niwari",
        city="Modinagar",
        district="Ghaziabad",
        municipality=None,
        state="Uttar Pradesh",
        country="India",
        postal_code="201204",
        source="OpenStreetMap Nominatim",
        osm_type=None,
        osm_class=None,
        road_ref=None,
        raw_payload={},
    )


original_reverse_geocode = geocoding_service._provider.reverse_geocode

try:
    geocoding_service._provider.reverse_geocode = fake_reverse_geocode

    result = geocoding_service.resolve(
        28.8385,
        77.5800,
        accuracy_m=10.0,
    )

    norm_loc, road_id, segment_ctx, source_status = result

    print("=== ACTUAL GEOCODING FALLBACK TEST ===")
    print("ROAD:", norm_loc.road)
    print("ROAD ID:", road_id.road_name)
    print("ROAD REF:", road_id.road_reference)
    print("SEGMENT ID:", segment_ctx.road_identifier)
    print("SEGMENT ROAD:", segment_ctx.road_name)
    print("SOURCE:", segment_ctx.source)
    print("METHOD:", segment_ctx.matching_method)
    print("DISTANCE:", segment_ctx.distance_to_identified_road_m)
    print("QUALITY:", segment_ctx.matching_quality)
    print("SOURCE STATUS:", source_status)

finally:
    geocoding_service._provider.reverse_geocode = original_reverse_geocode