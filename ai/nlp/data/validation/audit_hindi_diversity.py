from pathlib import Path
import json
import re
from collections import Counter, defaultdict


DATA_DIR = Path(__file__).resolve().parent.parent
DATASET_PATH = DATA_DIR / "dataset_cvki_hindi_v2.jsonl"

def normalize_hindi(text: str) -> str:
    text = text.lower().strip()

    # Known context names -> placeholder
    contexts = [
        "mg road",
        "nh-24",
        "nh-58",
        "mathura",
        "bareilly",
        "ghaziabad",
        "delhi",
        "meerut",
        "lucknow",
        "agra",
        "noida",
        "gurugram",
        "gurgaon",
        "kanpur",
        "jaipur",
        "varanasi",
        "aligarh",
        "moradabad",
        "haldwani",
        "dehradun",
        "haridwar",
        "roorkee",
        "raj nagar",
        "kaushambi",
        "vaishali",
        "indirapuram",
        "ring road",
        "gt road",
        "haper road",
        "hapur road",
        "dadri road",
        "mall road",
        "kanpur road",
        "shaheed path",
        "outer ring road",
        "sector 62",
        "noida-greater noida expressway",
        "delhi-meerut road",
        "delhi-meerut expressway",
        "lucknow-bareilly road",
        "modinagar railway station",
        "varanasi junction",
        "aligarh junction",
        "lucknow airport",
        "ghaziabad railway station",
        "muradnagar railway station",
        "meerut cantt railway station",
        "faridabad railway station",
        "kanpur central",
        "prayagraj junction",
        "kashmere gate",
        "meerut bypass",
    ]

    for context in sorted(contexts, key=len, reverse=True):
        text = re.sub(
            re.escape(context),
            "<CONTEXT>",
            text,
            flags=re.IGNORECASE,
        )

    # Normalize numbers
    text = re.sub(r"\d+", "<NUM>", text)

    # Normalize whitespace
    text = re.sub(r"\s+", " ", text)

    return text.strip()


def load_records():
    records = []

    with DATASET_PATH.open("r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                records.append(json.loads(line))

    return records


def main():
    print("--- CVKI Hindi Diversity Audit ---")
    print()
    print(f"Dataset: {DATASET_PATH}")

    records = load_records()

    hindi = [
        r for r in records
        if r["language"] == "hi"
    ]

    print(f"Total Hindi records: {len(hindi)}")

    # ---------------------------------------------------------
    # Category distribution
    # ---------------------------------------------------------

    category_counts = Counter(
        r["category"] for r in hindi
    )

    print()
    print("Hindi Category Distribution")
    print("---------------------------")

    for category, count in category_counts.most_common():
        print(f"{category}: {count}")

    # ---------------------------------------------------------
    # Template families
    # ---------------------------------------------------------

    families = defaultdict(list)

    for record in hindi:
        key = normalize_hindi(record["text"])
        families[key].append(record)

    repeated = {
        key: items
        for key, items in families.items()
        if len(items) > 1
    }

    print()
    print("Hindi Template Families")
    print("-----------------------")
    print(f"Unique families: {len(families)}")
    print(f"Repeated families: {len(repeated)}")
    print(
        "Records in repeated families: "
        f"{sum(len(v) for v in repeated.values())}"
    )

    # ---------------------------------------------------------
    # Frequency buckets
    # ---------------------------------------------------------

    frequency = Counter(
        len(items)
        for items in families.values()
    )

    print()
    print("Template Frequency Distribution")
    print("-------------------------------")

    for freq in sorted(frequency):
        print(
            f"{freq} occurrence(s): "
            f"{frequency[freq]} families"
        )

    # ---------------------------------------------------------
    # Top 30 repeated families
    # ---------------------------------------------------------

    print()
    print("Top 30 Hindi Template Families")
    print("-------------------------------")

    for index, (template, items) in enumerate(
        sorted(
            repeated.items(),
            key=lambda x: len(x[1]),
            reverse=True,
        )[:30],
        start=1,
    ):
        print()
        print(
            f"[{index}] "
            f"Count: {len(items)}"
        )
        print(f"Template: {template}")

        for item in items[:4]:
            print(
                f"  - "
                f"{item['category']} | "
                f"{item['text']}"
            )

    # ---------------------------------------------------------
    # Category-wise template concentration
    # ---------------------------------------------------------

    print()
    print("Category-wise Hindi Template Concentration")
    print("------------------------------------------")

    for category in sorted(category_counts):
        items = [
            r for r in hindi
            if r["category"] == category
        ]

        category_families = Counter(
            normalize_hindi(r["text"])
            for r in items
        )

        repeated_records = sum(
            count
            for count in category_families.values()
            if count > 1
        )

        unique_count = len(category_families)

        diversity = (
            unique_count / len(items) * 100
            if items
            else 0
        )

        concentration = (
            repeated_records / len(items) * 100
            if items
            else 0
        )

        print(
            f"{category}: "
            f"{len(items)} records | "
            f"{unique_count} families | "
            f"{diversity:.2f}% unique-family ratio | "
            f"{concentration:.2f}% repeated-family records"
        )

    print()
    print("Audit Complete")
    print("--------------")


if __name__ == "__main__":
    main()