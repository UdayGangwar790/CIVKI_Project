from pathlib import Path
import json
import re
from collections import Counter


# ============================================================
# PATH
# ============================================================

DATA_DIR = Path(__file__).resolve().parent.parent

DATASET_PATH = DATA_DIR / "dataset_cvki_final_4000.jsonl"


# ============================================================
# KEYWORDS
# ============================================================

CATEGORY_KEYWORDS = {
    "open_damaged_manhole": [
        "manhole",
        "sewer",
        "drain",
        "khula",
        "gaddha",
        "dhakkan",
    ],
    "damaged_missing_road_sign": [
        "sign",
        "signboard",
        "traffic sign",
        "road sign",
        "board",
        "signal",
        "warning",
        "direction",
    ],
    "road_waterlogging": [
        "water",
        "waterlogging",
        "flood",
        "paani",
        "pani",
        "jalbharav",
        "dooba",
        "flooded",
    ],
    "other_civic_issue": [
        "garbage",
        "kachra",
        "streetlight",
        "light",
        "footpath",
        "drain",
        "waste",
        "cleaning",
        "road",
    ],
}


CRITICAL_TERMS = [
    "dangerous",
    "accident",
    "fatal",
    "life",
    "injury",
    "injured",
    "death",
    "critical",
    "jaan",
]

HIGH_TERMS = [
    "danger",
    "risk",
    "hazard",
    "unsafe",
    "blocked",
    "major",
    "serious",
    "heavy",
]


# ============================================================
# LOAD
# ============================================================

def load_dataset():

    records = []

    with DATASET_PATH.open(
        "r",
        encoding="utf-8",
    ) as f:

        for line in f:

            line = line.strip()

            if line:
                records.append(
                    json.loads(line)
                )

    return records


# ============================================================
# CATEGORY CHECK
# ============================================================

def category_warning(record):

    category = record["category"]
    text = record["text"].lower()

    keywords = CATEGORY_KEYWORDS.get(
        category,
        [],
    )

    return not any(
        keyword in text
        for keyword in keywords
    )


# ============================================================
# SEVERITY/RISK CHECK
# ============================================================

def severity_risk_warning(record):

    text = record["text"].lower()
    category = record["category"]

    has_critical = any(
        term in text
        for term in CRITICAL_TERMS
    )

    has_high = any(
        term in text
        for term in HIGH_TERMS
    )

    severity = record["severity"]
    risk = record["risk"]

    # These checks are deliberately conservative.
    # They identify records worth manually inspecting,
    # not automatically mark them as wrong.

    if category == "open_damaged_manhole":

        if severity == "critical":
            return not (
                has_critical
                or risk == "life_safety"
            )

        if severity == "high":
            return risk not in {
                "public_safety",
                "life_safety",
            }

    if category == "damaged_missing_road_sign":

        if severity == "high":
            return risk not in {
                "public_safety",
                "life_safety",
            }

        if severity == "medium":
            return risk not in {
                "traffic_disruption",
                "public_safety",
            }

    if category == "road_waterlogging":

        if severity == "high":
            return risk not in {
                "public_safety",
                "life_safety",
            }

        if severity == "medium":
            return risk not in {
                "traffic_disruption",
                "public_safety",
            }

    if category == "other_civic_issue":

        if severity == "low":
            return risk not in {
                "none",
                "property_damage",
                "public_safety",
            }

        if severity == "medium":
            return risk not in {
                "property_damage",
                "public_safety",
                "traffic_disruption",
            }

    return False


# ============================================================
# PRINT RECORD
# ============================================================

def print_record(record):

    print("-" * 70)

    print(
        f"ID       : {record['id']}"
    )

    print(
        f"Language : {record['language']}"
    )

    print(
        f"Category : {record['category']}"
    )

    print(
        f"Severity : {record['severity']}"
    )

    print(
        f"Risk     : {record['risk']}"
    )

    print(
        f"Entities : {record['entities']}"
    )

    print(
        f"Text     : {record['text']}"
    )


# ============================================================
# MAIN
# ============================================================

def main():

    print(
        "--- CVKI Authenticity Issue Inspector ---"
    )

    records = load_dataset()

    category_issues = []
    severity_issues = []

    for record in records:

        if category_warning(record):
            category_issues.append(record)

        if severity_risk_warning(record):
            severity_issues.append(record)

    print()
    print(
        f"Category warning records: "
        f"{len(category_issues)}"
    )

    print(
        f"Severity/risk warning records: "
        f"{len(severity_issues)}"
    )

    # --------------------------------------------------------
    # Category warning samples
    # --------------------------------------------------------

    print()
    print("=" * 70)
    print("CATEGORY WARNING SAMPLES")
    print("=" * 70)

    for record in category_issues[:25]:
        print_record(record)

    # --------------------------------------------------------
    # Severity/risk warning samples
    # --------------------------------------------------------

    print()
    print("=" * 70)
    print("SEVERITY/RISK WARNING SAMPLES")
    print("=" * 70)

    for record in severity_issues[:25]:
        print_record(record)

    # --------------------------------------------------------
    # Language × category examples
    # --------------------------------------------------------

    print()
    print("=" * 70)
    print("LANGUAGE × CATEGORY SAMPLE")
    print("=" * 70)

    groups = {}

    for record in records:

        key = (
            record["language"],
            record["category"],
        )

        if key not in groups:
            groups[key] = []

        groups[key].append(record)

    for key in sorted(groups.keys()):

        print()
        print(
            f"{key[0]} / {key[1]}"
        )

        for record in groups[key][:2]:

            print(
                f"- {record['text']}"
            )

    print()
    print("=" * 70)
    print("INSPECTION COMPLETE")
    print("=" * 70)


if __name__ == "__main__":
    main()