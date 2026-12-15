from pathlib import Path
import json
import random
from collections import Counter, defaultdict


# ============================================================
# PATHS
# ============================================================

DATA_DIR = Path(__file__).resolve().parent.parent

INPUT_PATH = DATA_DIR / "dataset_cvki_final_4000_v2.jsonl"
OUTPUT_DIR = DATA_DIR / "split"

TRAIN_PATH = OUTPUT_DIR / "train.jsonl"
VALIDATION_PATH = OUTPUT_DIR / "validation.jsonl"
TEST_PATH = OUTPUT_DIR / "test.jsonl"

SEED = 42


# ============================================================
# LOAD DATASET
# ============================================================

def load_dataset():
    records = []

    with INPUT_PATH.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()

            if line:
                records.append(json.loads(line))

    return records


# ============================================================
# STRATIFIED SPLIT
# ============================================================

def stratified_split(records):
    """
    Stratify by:
        category + language

    Each category-language group contains:
        200 records

    Split:
        160 train
         20 validation
         20 test
    """

    groups = defaultdict(list)

    for record in records:
        key = (
            record["category"],
            record["language"],
        )

        groups[key].append(record)

    rng = random.Random(SEED)

    train = []
    validation = []
    test = []

    for key in sorted(groups.keys()):

        group = groups[key]

        rng.shuffle(group)

        total = len(group)

        train_count = int(total * 0.80)
        validation_count = int(total * 0.10)

        train.extend(group[:train_count])

        validation.extend(
            group[
                train_count:
                train_count + validation_count
            ]
        )

        test.extend(
            group[
                train_count + validation_count:
            ]
        )

    # Shuffle final datasets
    rng.shuffle(train)
    rng.shuffle(validation)
    rng.shuffle(test)

    return train, validation, test


# ============================================================
# WRITE JSONL
# ============================================================

def write_jsonl(path, records):

    with path.open("w", encoding="utf-8") as f:

        for record in records:

            f.write(
                json.dumps(
                    record,
                    ensure_ascii=False,
                )
                + "\n"
            )


# ============================================================
# DISTRIBUTION REPORT
# ============================================================

def print_distribution(name, records):

    print()
    print("=" * 60)
    print(name)
    print("=" * 60)

    print(f"Total records: {len(records)}")

    category_counts = Counter(
        r["category"]
        for r in records
    )

    language_counts = Counter(
        r["language"]
        for r in records
    )

    print()
    print("Category distribution:")

    for category, count in sorted(
        category_counts.items()
    ):
        print(
            f"{category}: {count}"
        )

    print()
    print("Language distribution:")

    for language, count in sorted(
        language_counts.items()
    ):
        print(
            f"{language}: {count}"
        )


# ============================================================
# MAIN
# ============================================================

def main():

    print("--- CVKI NLP Dataset Splitter ---")
    print()

    print(f"Input dataset : {INPUT_PATH}")

    records = load_dataset()

    print(
        f"Total records loaded: {len(records)}"
    )

    if len(records) != 4000:
        raise ValueError(
            f"Expected 4000 records, "
            f"found {len(records)}"
        )

    # Check duplicate IDs
    ids = [
        record["id"]
        for record in records
    ]

    if len(ids) != len(set(ids)):
        raise ValueError(
            "Duplicate IDs detected."
        )

    # Stratified split
    train, validation, test = stratified_split(
        records
    )

    # Final size validation
    if len(train) != 3200:
        raise ValueError(
            f"Expected 3200 training records, "
            f"found {len(train)}"
        )

    if len(validation) != 400:
        raise ValueError(
            f"Expected 400 validation records, "
            f"found {len(validation)}"
        )

    if len(test) != 400:
        raise ValueError(
            f"Expected 400 test records, "
            f"found {len(test)}"
        )

    # Check no overlap
    train_ids = {
        r["id"] for r in train
    }

    validation_ids = {
        r["id"] for r in validation
    }

    test_ids = {
        r["id"] for r in test
    }

    if train_ids & validation_ids:
        raise ValueError(
            "Train/validation overlap detected."
        )

    if train_ids & test_ids:
        raise ValueError(
            "Train/test overlap detected."
        )

    if validation_ids & test_ids:
        raise ValueError(
            "Validation/test overlap detected."
        )

    # Create output directory
    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    # Write files
    write_jsonl(
        TRAIN_PATH,
        train,
    )

    write_jsonl(
        VALIDATION_PATH,
        validation,
    )

    write_jsonl(
        TEST_PATH,
        test,
    )

    # Reports
    print()
    print("Split completed successfully.")

    print_distribution(
        "TRAIN",
        train,
    )

    print_distribution(
        "VALIDATION",
        validation,
    )

    print_distribution(
        "TEST",
        test,
    )

    print()
    print("=" * 60)
    print("OUTPUT FILES")
    print("=" * 60)

    print(f"Train      : {TRAIN_PATH}")
    print(f"Validation : {VALIDATION_PATH}")
    print(f"Test       : {TEST_PATH}")

    print()
    print("Dataset split PASSED.")


if __name__ == "__main__":
    main()