import json
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent

ORIGINAL_PATH = DATA_DIR / "dataset_cvki_final_4000.jsonl"
HINDI_V2_PATH = DATA_DIR / "dataset_cvki_hindi_v2.jsonl"
OUTPUT_PATH = DATA_DIR / "dataset_cvki_final_4000_v2.jsonl"
BACKUP_PATH = DATA_DIR / "dataset_cvki_final_4000_backup.jsonl"


def load_jsonl(path):
    with path.open("r", encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


print("--- CVKI Hindi V2 Merge ---")

original = load_jsonl(ORIGINAL_PATH)
hindi_v2 = load_jsonl(HINDI_V2_PATH)

print(f"Original records : {len(original)}")
print(f"Hindi V2 records : {len(hindi_v2)}")

if len(original) != 4000:
    raise ValueError(f"Expected 4000 original records, got {len(original)}")

if len(hindi_v2) != 1000:
    raise ValueError(f"Expected 1000 Hindi V2 records, got {len(hindi_v2)}")

if any(r.get("language") != "hi" for r in hindi_v2):
    raise ValueError("Hindi V2 contains non-Hindi records")

# Backup original dataset
if not BACKUP_PATH.exists():
    BACKUP_PATH.write_text(
        ORIGINAL_PATH.read_text(encoding="utf-8"),
        encoding="utf-8",
    )
    print(f"Backup created: {BACKUP_PATH}")
else:
    print(f"Backup already exists: {BACKUP_PATH}")

# Keep all non-Hindi records from original dataset
non_hindi = [
    r for r in original
    if r.get("language") != "hi"
]

print(f"Non-Hindi records kept: {len(non_hindi)}")

# Final dataset = non-Hindi original + Hindi V2
merged = non_hindi + hindi_v2

if len(merged) != 4000:
    raise ValueError(f"Expected 4000 merged records, got {len(merged)}")

# Safety checks
ids = [r["id"] for r in merged]
texts = [r["text"] for r in merged]

if len(set(ids)) != 4000:
    raise ValueError("Duplicate IDs found after merge")

if len(set(texts)) != 4000:
    raise ValueError("Duplicate texts found after merge")

with OUTPUT_PATH.open("w", encoding="utf-8") as f:
    for record in merged:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")

print()
print("Merge completed successfully.")
print(f"Final records : {len(merged)}")
print(f"Unique IDs    : {len(set(ids))}")
print(f"Unique texts  : {len(set(texts))}")
print(f"Output        : {OUTPUT_PATH}")