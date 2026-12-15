from pathlib import Path
import json
from collections import Counter


DATA_DIR = Path(__file__).resolve().parent.parent
DATASET_PATH = DATA_DIR / "dataset_cvki_final_4000_v2.jsonl"
def load_dataset():
    records = []

    with open(DATASET_PATH, "r", encoding="utf-8") as f:
        for line_number, line in enumerate(f, start=1):
            if not line.strip():
                continue

            record = json.loads(line)
            records.append((line_number, record))

    return records


def audit_dataset():

    print("\n--- CVKI NLP Dataset Quality Audit ---")
    print(f"Dataset: {DATASET_PATH}\n")

    records = load_dataset()

    print(f"Total records: {len(records)}")

    # --------------------------------------------------------
    # IDs
    # --------------------------------------------------------

    ids = [record.get("id") for _, record in records]
    duplicate_ids = [
        item
        for item, count in Counter(ids).items()
        if count > 1
    ]

    print("\nID Audit")
    print("--------")
    print("Unique IDs:", len(set(ids)))
    print("Duplicate IDs:", duplicate_ids if duplicate_ids else "None")

    # --------------------------------------------------------
    # Text duplicates
    # --------------------------------------------------------

    texts = [
        record.get("text", "").strip().lower()
        for _, record in records
    ]

    duplicate_texts = [
        item
        for item, count in Counter(texts).items()
        if count > 1
    ]

    print("\nText Audit")
    print("----------")
    print(
        "Unique texts:",
        len(set(texts))
    )
    print(
        "Duplicate texts:",
        len(duplicate_texts)
    )

    if duplicate_texts:
        for text in duplicate_texts[:10]:
            print(" -", text)

    # --------------------------------------------------------
    # Category distribution
    # --------------------------------------------------------

    categories = Counter(
        record.get("category")
        for _, record in records
    )

    print("\nCategory Distribution")
    print("---------------------")

    for category, count in categories.items():
        print(f"{category}: {count}")

    # --------------------------------------------------------
    # Language distribution
    # --------------------------------------------------------

    languages = Counter(
        record.get("language")
        for _, record in records
    )

    print("\nLanguage Distribution")
    print("---------------------")

    for language, count in languages.items():
        print(f"{language}: {count}")

    # --------------------------------------------------------
    # Severity distribution
    # --------------------------------------------------------

    severities = Counter(
        record.get("severity")
        for _, record in records
    )

    print("\nSeverity Distribution")
    print("---------------------")

    for severity, count in severities.items():
        print(f"{severity}: {count}")

    # --------------------------------------------------------
    # Risk distribution
    # --------------------------------------------------------

    risks = Counter(
        record.get("risk")
        for _, record in records
    )

    print("\nRisk Distribution")
    print("-----------------")

    for risk, count in risks.items():
        print(f"{risk}: {count}")

    # --------------------------------------------------------
    # Short complaints
    # --------------------------------------------------------

    short_records = []

    for line_number, record in records:

        text = record.get("text", "").strip()

        if len(text) < 20:
            short_records.append(
                (line_number, record.get("id"), text)
            )

    print("\nShort Text Audit")
    print("----------------")

    print(
        "Texts shorter than 20 characters:",
        len(short_records)
    )

    for item in short_records[:20]:
        print(
            f" - Line {item[0]} | {item[1]} | {item[2]}"
        )

    # --------------------------------------------------------
    # Entity coverage
    # --------------------------------------------------------

    entity_counts = Counter()

    for _, record in records:

        entities = record.get("entities", {})

        for entity_name in [
            "location",
            "road",
            "landmark",
        ]:

            values = entities.get(entity_name, [])

            if values:
                entity_counts[entity_name] += 1

    print("\nEntity Coverage")
    print("---------------")

    for entity_name in [
        "location",
        "road",
        "landmark",
    ]:

        print(
            f"{entity_name}: "
            f"{entity_counts[entity_name]}/{len(records)}"
        )

    # --------------------------------------------------------
    # Category + severity combinations
    # --------------------------------------------------------

    category_severity = Counter(
        (
            record.get("category"),
            record.get("severity"),
        )
        for _, record in records
    )

    print("\nCategory Ã— Severity")
    print("-------------------")

    for (category, severity), count in sorted(
        category_severity.items()
    ):

        print(
            f"{category} | "
            f"{severity}: {count}"
        )

    # --------------------------------------------------------
    # Category + risk combinations
    # --------------------------------------------------------

    category_risk = Counter(
        (
            record.get("category"),
            record.get("risk"),
        )
        for _, record in records
    )

    print("\nCategory Ã— Risk")
    print("----------------")

    for (category, risk), count in sorted(
        category_risk.items()
    ):

        print(
            f"{category} | "
            f"{risk}: {count}"
        )

    # --------------------------------------------------------
    # Final summary
    # --------------------------------------------------------

    print("\nAudit Complete")
    print("--------------")

    if duplicate_ids:
        print("WARNING: Duplicate IDs found.")

    if duplicate_texts:
        print("WARNING: Duplicate complaint texts found.")

    if short_records:
        print(
            "WARNING:",
            len(short_records),
            "very short complaint(s) found."
        )

    print("\nCVKI dataset quality audit completed.")


if __name__ == "__main__":
    audit_dataset()
