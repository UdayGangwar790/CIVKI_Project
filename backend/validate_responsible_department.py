from pathlib import Path
import pandas as pd

GIS_DIR = Path("data/gis")

FILES = [
    GIS_DIR / "CVKI_Modinagar_Road_Jurisdiction_FINAL.xlsx",
    GIS_DIR / "CVKI_Muradnagar_Road_Jurisdiction_FINAL.xlsx",
]

ALLOWED_DEPARTMENTS = {
    "PWD",
    "Municipal Authority",
    "NHAI",
    "Pending / Unknown",
}

TOTAL_EXPECTED = {
    "CVKI_Modinagar_Road_Jurisdiction_FINAL.xlsx": 28,
    "CVKI_Muradnagar_Road_Jurisdiction_FINAL.xlsx": 24,
}

REQUIRED_COLUMNS = {
    "canonical_road_id",
    "road_name",
    "authority",
    "maintaining_authority",
    "geometry_verified",
    "auto_route_allowed",
    "responsible_department",
}


for path in FILES:
    print("\n" + "=" * 70)
    print(path.name)
    print("=" * 70)

    if not path.exists():
        print("FAIL: FILE NOT FOUND")
        continue

    df = pd.read_excel(path)

    passed = True

    # 1. Record count
    expected = TOTAL_EXPECTED[path.name]
    actual = len(df)

    print(f"RECORD COUNT: {actual} / {expected}")

    if actual != expected:
        print("FAIL: Record count changed")
        passed = False
    else:
        print("PASS: Record count")

    # 2. Required columns
    missing = REQUIRED_COLUMNS - set(df.columns)

    if missing:
        print("FAIL: Missing columns:", sorted(missing))
        passed = False
    else:
        print("PASS: Required columns")

    # 3. Responsible department values
    invalid_departments = sorted(
        set(df["responsible_department"].dropna().astype(str))
        - ALLOWED_DEPARTMENTS
    )

    if invalid_departments:
        print("FAIL: Invalid department values:", invalid_departments)
        passed = False
    else:
        print("PASS: Department values")

    # 4. Null responsible department
    null_departments = int(df["responsible_department"].isna().sum())

    print(f"NULL responsible_department: {null_departments}")

    if null_departments:
        print("FAIL: NULL department values found")
        passed = False
    else:
        print("PASS: No NULL department values")

    # 5. Road IDs
    null_ids = int(df["canonical_road_id"].isna().sum())

    print(f"NULL canonical_road_id: {null_ids}")

    if null_ids:
        print("FAIL: Road IDs missing")
        passed = False
    else:
        print("PASS: Road IDs preserved")

    # 6. Duplicate road IDs
    duplicate_ids = int(
        df["canonical_road_id"].duplicated().sum()
    )

    print(f"DUPLICATE canonical_road_id: {duplicate_ids}")

    if duplicate_ids:
        print(
            "WARNING: Duplicate canonical road IDs exist "
            "(may be intentional)."
        )
    else:
        print("PASS: No duplicate canonical road IDs")

    # 7. Routing safety
    geometry_verified = (
        df["geometry_verified"]
        .astype(str)
        .str.strip()
        .str.lower()
        .isin({"true", "verified", "yes", "1"})
    )

    auto_route = (
        df["auto_route_allowed"]
        .astype(str)
        .str.strip()
        .str.lower()
        .isin({"true", "yes", "1"})
    )

    unsafe_routing = int(
        (auto_route & ~geometry_verified).sum()
    )

    enabled_routing = int(auto_route.sum())

    print(f"UNSAFE ROUTING ROWS: {unsafe_routing}")
    print(f"AUTO ROUTE ENABLED: {enabled_routing}")

    if unsafe_routing:
        print("FAIL: Unsafe routing flags found")
        passed = False
    else:
        print("PASS: Routing safety")

    # 8. Department distribution
    print("\nDEPARTMENT DISTRIBUTION:")
    print(
        df["responsible_department"]
        .value_counts(dropna=False)
        .to_string()
    )

    # 9. Maintenance field untouched / informational check
    print("\nMAINTENANCE AUTHORITY VALUES:")
    print(
        df["maintaining_authority"]
        .value_counts(dropna=False)
        .to_string()
    )

    # Final result
    print("\nVALIDATION RESULT:")
    print("PASS" if passed else "FAIL")


print("\n" + "=" * 70)
print("STEP 2 DATASET VALIDATION COMPLETE")
print("=" * 70)