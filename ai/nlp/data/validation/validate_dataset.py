from pathlib import Path
import json


DATA_DIR = Path(__file__).resolve().parent.parent

DATASET_PATH = DATA_DIR / "dataset_cvki_final_4000_v2.jsonl"
LABELS_PATH = DATA_DIR / "labels.json"


REQUIRED_FIELDS = {
    "id",
    "text",
    "language",
    "category",
    "severity",
    "risk",
    "entities",
}


def load_labels():
    with open(LABELS_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def validate_record(record, labels, line_number):
    errors = []

    missing = REQUIRED_FIELDS - set(record.keys())

    if missing:
        errors.append(
            f"missing fields: {sorted(missing)}"
        )

    if not isinstance(record.get("id"), str):
        errors.append("id must be a string")

    if not isinstance(record.get("text"), str) or not record.get("text").strip():
        errors.append("text must be a non-empty string")

    if record.get("language") not in labels["languages"]:
        errors.append(
            f"invalid language: {record.get('language')}"
        )

    if record.get("category") not in labels["categories"]:
        errors.append(
            f"invalid category: {record.get('category')}"
        )

    if record.get("severity") not in labels["severity"]:
        errors.append(
            f"invalid severity: {record.get('severity')}"
        )

    if record.get("risk") not in labels["risk"]:
        errors.append(
            f"invalid risk: {record.get('risk')}"
        )

    entities = record.get("entities")

    if not isinstance(entities, dict):
        errors.append("entities must be an object")
    else:
        for entity in labels["entities"]:
            if entity not in entities:
                errors.append(
                    f"missing entity field: {entity}"
                )
            elif not isinstance(entities[entity], list):
                errors.append(
                    f"entity '{entity}' must be a list"
                )

    return errors


def validate_dataset():
    print("\n--- CVKI NLP Dataset Validator ---")
    print(f"Dataset: {DATASET_PATH}")
    print(f"Labels:  {LABELS_PATH}\n")

    if not LABELS_PATH.exists():
        print("ERROR: labels.json not found.")
        return

    if not DATASET_PATH.exists():
        print("ERROR: dataset.jsonl not found.")
        return

    labels = load_labels()

    total = 0
    valid = 0
    invalid = 0

    ids = set()
    texts = set()

    errors_found = []

    with open(DATASET_PATH, "r", encoding="utf-8") as f:

        for line_number, line in enumerate(f, start=1):

            if not line.strip():
                continue

            total += 1

            try:
                record = json.loads(line)
            except json.JSONDecodeError as e:
                invalid += 1
                errors_found.append(
                    f"Line {line_number}: invalid JSON - {e}"
                )
                continue

            record_errors = validate_record(
                record,
                labels,
                line_number,
            )

            record_id = record.get("id")
            record_text = record.get("text")

            if record_id in ids:
                record_errors.append(
                    f"duplicate id: {record_id}"
                )
            else:
                ids.add(record_id)

            if record_text in texts:
                record_errors.append(
                    "duplicate complaint text"
                )
            else:
                texts.add(record_text)

            if record_errors:
                invalid += 1

                for error in record_errors:
                    errors_found.append(
                        f"Line {line_number}: {error}"
                    )
            else:
                valid += 1

    print("Validation Summary")
    print("------------------")
    print(f"Total records : {total}")
    print(f"Valid records : {valid}")
    print(f"Invalid records: {invalid}")

    if errors_found:
        print("\nErrors:")
        for error in errors_found[:50]:
            print(f"- {error}")

        if len(errors_found) > 50:
            print(
                f"\n... and "
                f"{len(errors_found) - 50} more errors."
            )

    else:
        print("\nDataset validation PASSED.")


if __name__ == "__main__":
    validate_dataset()
