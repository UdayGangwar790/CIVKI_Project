import json
from pathlib import Path


SOURCE_PATH = (
    Path(__file__).resolve().parent.parent
    / "dataset_103_entity_candidate.jsonl"
)

OUTPUT_PATH = (
    Path(__file__).resolve().parent.parent
    / "dataset_103_entity_clean.jsonl"
)


GENERIC_LOCATION_VALUES = {
    "Yahan",
    "area",
    "Public area",
    "मेरा इलाका",
}

GENERIC_ROAD_VALUES = {
    "road",
    "Road",
    "roadside",
    "Roadside",
    "सड़क",
    "गली",
    "Local lane",
    "residential lane",
    "Residential lane",
    "road surface",
    "रास्ता",
    "alternate route",
    "रोड",
    "street",
    "Lane",
    "फुटपाथ",
    "Footpath",
    "footpath",
    "नाली",
    "Drain",
    "roadside drain",
}


def clean_entities(entities):
    return {
        "location": [
            value
            for value in entities.get("location", [])
            if value not in GENERIC_LOCATION_VALUES
        ],
        "road": [
            value
            for value in entities.get("road", [])
            if value not in GENERIC_ROAD_VALUES
        ],
        "landmark": [
            value
            for value in entities.get("landmark", [])
            if value.strip()
        ],
    }


def main():
    if OUTPUT_PATH.exists() and OUTPUT_PATH.stat().st_size > 0:
        print("ERROR: Output file already exists and is not empty.")
        print(f"Output: {OUTPUT_PATH}")
        return

    records = []

    with open(SOURCE_PATH, "r", encoding="utf-8") as f:
        for line in f:
            record = json.loads(line)

            record["entities"] = clean_entities(
                record.get("entities", {})
            )

            records.append(record)

    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        for record in records:
            f.write(
                json.dumps(
                    record,
                    ensure_ascii=False
                ) + "\n"
            )

    print("--- CVKI NLP Entity Cleaner ---")
    print(f"Input records : {len(records)}")
    print(f"Output        : {OUTPUT_PATH}")
    print("Entity cleaning completed.")


if __name__ == "__main__":
    main()
