from app.services.cvki_local_authority_provider import CVKILocalAuthorityProvider

provider = CVKILocalAuthorityProvider()

print("TOTAL RECORDS:", len(provider.records))

tests = [
    "Modinagar-Niwari Road",
    "Modinagar-Hapur Road",
    "Niwari Road",
    "Railway Road",
]

for road in tests:
    result = provider.lookup(
        latitude=28.68,
        longitude=77.50,
        context={"road": road},
    )

    print("\nROAD:", road)

    if result is None:
        print("RESULT: NOT FOUND")
        continue

    print("OWNER:", result.road_owner.name if result.road_owner else None)
    print(f"RESPONSIBLE DEPARTMENT: {result.responsible_department}")
    print(
        "MAINTENANCE:",
        result.maintenance_authority.name
        if result.maintenance_authority
        else None,
    )
    print(
        "CONTRACTOR:",
        result.builder_or_contractor.name
        if result.builder_or_contractor
        else None,
    )
    print("STATUS:", result.source_status)
