from pathlib import Path
import json
import re
from collections import Counter, defaultdict


DATA_DIR = Path(__file__).resolve().parent.parent
DATASET_PATH = DATA_DIR / "dataset_cvki_final_4000_v2.jsonl"

def normalize_text(text: str) -> str:
    text = text.lower().strip()

    # Context values ko generic placeholders se replace karo.
    # Isse location/road/landmark swap hone par same template detect hoga.
    replacements = [
        (
            r"\b(?:mg road|nh-24|nh 24|mathura|bareilly|ghaziabad|delhi|meerut|"
            r"lucknow|agra|noida|gurgaon|gurugram|kanpur|jaipur|varanasi|"
            r"aligarh|moradabad|haldwani|dehradun|haridwar|roorkee|"
            r"raj nagar|kaushambi|vaishali|indirapuram)\b",
            "<CONTEXT>",
        ),
    ]

    for pattern, replacement in replacements:
        text = re.sub(pattern, replacement, text, flags=re.IGNORECASE)

    # Devanagari/English alphanumeric words ko preserve karte hue
    # punctuation normalize karo.
    text = re.sub(r"\s+", " ", text)

    return text


def skeleton(text: str) -> str:
    """
    More aggressive structural normalization.
    Replaces common civic context phrases and numbers.
    """

    text = text.lower().strip()

    # Common context-bearing phrases
    patterns = [
        r"यह शिकायत .*? से मिली है",
        r"यह समस्या .*? के पास है",
        r"समस्या .*? पर दर्ज की गई है",
        r"शिकायत .*? से प्राप्त हुई है",
        r"reported near .*",
        r"reported at .*",
        r"complaint received from .*",
        r"issue reported near .*",
        r"issue is reported at .*",
        r"problem is near .*",
        r"problem reported at .*",
    ]

    for pattern in patterns:
        text = re.sub(pattern, "<CONTEXT_PHRASE>", text, flags=re.IGNORECASE)

    # Common location/context names
    context_words = [
        "mg road",
        "nh-24",
        "nh 24",
        "mathura",
        "bareilly",
        "ghaziabad",
        "delhi",
        "meerut",
        "lucknow",
        "agra",
        "noida",
        "gurgaon",
        "gurugram",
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
    ]

    for word in context_words:
        text = re.sub(
            re.escape(word),
            "<CONTEXT>",
            text,
            flags=re.IGNORECASE,
        )

    # Numbers
    text = re.sub(r"\d+", "<NUM>", text)

    # Whitespace
    text = re.sub(r"\s+", " ", text)

    return text.strip()


def load_dataset():
    records = []

    with DATASET_PATH.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()

            if line:
                records.append(json.loads(line))

    return records


def print_top(counter, title, limit=15):
    print()
    print(title)
    print("-" * len(title))

    for value, count in counter.most_common(limit):
        print(f"{count:4d} | {value}")


def main():
    print("--- CVKI NLP Template / Diversity Audit ---")
    print()
    print(f"Dataset: {DATASET_PATH}")

    records = load_dataset()

    print(f"Total records: {len(records)}")

    # ---------------------------------------------------------
    # 1. Exact normalized templates
    # ---------------------------------------------------------

    normalized_counter = Counter()

    for record in records:
        normalized_counter[
            normalize_text(record["text"])
        ] += 1

    repeated_normalized = {
        text: count
        for text, count in normalized_counter.items()
        if count > 1
    }

    repeated_records = sum(repeated_normalized.values())

    print()
    print("Normalized Template Audit")
    print("-------------------------")
    print(f"Unique normalized templates: {len(normalized_counter)}")
    print(f"Repeated normalized templates: {len(repeated_normalized)}")
    print(f"Records in repeated templates: {repeated_records}")

    if normalized_counter:
        diversity_ratio = (
            len(normalized_counter) / len(records)
        ) * 100

        print(
            f"Normalized diversity ratio: "
            f"{diversity_ratio:.2f}%"
        )

    # ---------------------------------------------------------
    # 2. Aggressive skeleton analysis
    # ---------------------------------------------------------

    skeleton_counter = Counter()
    skeleton_records = defaultdict(list)

    for record in records:
        s = skeleton(record["text"])

        skeleton_counter[s] += 1
        skeleton_records[s].append(record)

    repeated_skeletons = {
        s: count
        for s, count in skeleton_counter.items()
        if count > 1
    }

    repeated_skeleton_records = sum(
        repeated_skeletons.values()
    )

    print()
    print("Skeleton Audit")
    print("--------------")
    print(f"Unique skeletons: {len(skeleton_counter)}")
    print(f"Repeated skeletons: {len(repeated_skeletons)}")
    print(
        f"Records belonging to repeated skeletons: "
        f"{repeated_skeleton_records}"
    )

    if skeleton_counter:
        skeleton_diversity = (
            len(skeleton_counter) / len(records)
        ) * 100

        print(
            f"Skeleton diversity ratio: "
            f"{skeleton_diversity:.2f}%"
        )

    # ---------------------------------------------------------
    # 3. Top repeated skeletons
    # ---------------------------------------------------------

    print_top(
        skeleton_counter,
        "Top 20 Repeated Skeletons",
        20,
    )

    # ---------------------------------------------------------
    # 4. Category-wise diversity
    # ---------------------------------------------------------

    category_data = defaultdict(list)

    for record in records:
        category_data[
            record["category"]
        ].append(record)

    print()
    print("Category-wise Diversity")
    print("-----------------------")

    for category, items in sorted(category_data.items()):
        unique_skeletons = len(
            {
                skeleton(item["text"])
                for item in items
            }
        )

        ratio = (
            unique_skeletons / len(items) * 100
            if items
            else 0
        )

        print(
            f"{category}: "
            f"{len(items)} records | "
            f"{unique_skeletons} skeletons | "
            f"{ratio:.2f}% diversity"
        )

    # ---------------------------------------------------------
    # 5. Language-wise diversity
    # ---------------------------------------------------------

    language_data = defaultdict(list)

    for record in records:
        language_data[
            record["language"]
        ].append(record)

    print()
    print("Language-wise Diversity")
    print("-----------------------")

    for language, items in sorted(language_data.items()):
        unique_skeletons = len(
            {
                skeleton(item["text"])
                for item in items
            }
        )

        ratio = (
            unique_skeletons / len(items) * 100
            if items
            else 0
        )

        print(
            f"{language}: "
            f"{len(items)} records | "
            f"{unique_skeletons} skeletons | "
            f"{ratio:.2f}% diversity"
        )

    # ---------------------------------------------------------
    # 6. Category × Language diversity
    # ---------------------------------------------------------

    combo_data = defaultdict(list)

    for record in records:
        key = (
            record["category"],
            record["language"],
        )

        combo_data[key].append(record)

    print()
    print("Category × Language Diversity")
    print("------------------------------")

    for (category, language), items in sorted(
        combo_data.items()
    ):
        unique_skeletons = len(
            {
                skeleton(item["text"])
                for item in items
            }
        )

        ratio = (
            unique_skeletons / len(items) * 100
            if items
            else 0
        )

        print(
            f"{category} | {language}: "
            f"{len(items)} records | "
            f"{unique_skeletons} skeletons | "
            f"{ratio:.2f}% diversity"
        )

    # ---------------------------------------------------------
    # 7. Show examples from most repeated skeletons
    # ---------------------------------------------------------

    print()
    print("Examples From Top Repeated Skeletons")
    print("-------------------------------------")

    for index, (skel, count) in enumerate(
        skeleton_counter.most_common(10),
        start=1,
    ):
        if count <= 1:
            continue

        print()
        print(f"[{index}] Count: {count}")
        print(f"Skeleton: {skel}")

        examples = skeleton_records[skel][:3]

        for example in examples:
            print(
                f"  - "
                f"[{example['language']}] "
                f"{example['text']}"
            )

    # ---------------------------------------------------------
    # Final verdict
    # ---------------------------------------------------------

    print()
    print("Audit Complete")
    print("--------------")

    print(
        "This audit measures structural/template diversity. "
        "It does not determine whether complaints are real-world "
        "authentic or human-written."
    )


if __name__ == "__main__":
    main()