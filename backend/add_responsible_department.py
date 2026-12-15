from pathlib import Path
import shutil
import pandas as pd

GIS_DIR = Path("data/gis")

FILES = [
    GIS_DIR / "CVKI_Modinagar_Road_Jurisdiction_FINAL.xlsx",
    GIS_DIR / "CVKI_Muradnagar_Road_Jurisdiction_FINAL.xlsx",
]


def classify_department(value):
    if pd.isna(value):
        return "Pending / Unknown"

    text = str(value).strip().lower()

    # PWD
    if "pwd" in text or "public works" in text:
        return "PWD"

    # NHAI
    if "nhai" in text or "national highways authority" in text:
        return "NHAI"

    # Municipal authorities
    if (
        "nagar palika" in text
        or "nagar panchayat" in text
        or "npp" in text
        or "municipal" in text
        or "municipality" in text
        or "urban local body" in text
    ):
        return "Municipal Authority"

    return "Pending / Unknown"


for path in FILES:
    print(f"\n===== {path.name} =====")

    if not path.exists():
        print("FILE NOT FOUND:", path)
        continue

    backup = path.with_name(
        path.stem + "_BEFORE_RESPONSIBLE_DEPARTMENT.xlsx"
    )

    if not backup.exists():
        shutil.copy2(path, backup)
        print("BACKUP CREATED:", backup.name)
    else:
        print("BACKUP ALREADY EXISTS:", backup.name)

    df = pd.read_excel(path)

    if "authority" not in df.columns:
        print("ERROR: authority column not found")
        print("Available columns:", list(df.columns))
        continue

    df["responsible_department"] = df["authority"].apply(
        classify_department
    )

    print("\nRESPONSIBLE DEPARTMENT COUNTS:")
    print(df["responsible_department"].value_counts(dropna=False))

    print("\nUNRESOLVED RECORDS:")
    unresolved = df[
        df["responsible_department"].isin(
            ["Pending / Unknown"]
        )
    ]

    if unresolved.empty:
        print("NONE")
    else:
        cols = [
            c
            for c in [
                "canonical_road_id",
                "road_name",
                "authority",
                "responsible_department",
            ]
            if c in df.columns
        ]
        print(unresolved[cols].to_string(index=False))

    df.to_excel(path, index=False)

    print("\nUPDATED:", path.name)
    print("TOTAL RECORDS:", len(df))


print("\n====================================")
print("RESPONSIBLE DEPARTMENT STEP COMPLETE")
print("====================================")