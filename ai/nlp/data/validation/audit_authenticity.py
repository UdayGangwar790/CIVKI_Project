from pathlib import Path
import json
import re
from collections import Counter, defaultdict
from difflib import SequenceMatcher


# ============================================================
# PATH
# ============================================================

DATA_DIR = Path(__file__).resolve().parent.parent

DATASET_PATH = DATA_DIR / "dataset_cvki_final_4000.jsonl"


# ============================================================
# CONFIG
# ============================================================

MIN_TEXT_LENGTH = 20
NEAR_DUPLICATE_THRESHOLD = 0.92

EXPECTED_CATEGORIES = {
    "open_damaged_manhole",
    "damaged_missing_road_sign",
    "road_waterlogging",
    "other_civic_issue",
}

EXPECTED_LANGUAGES = {
    "hi",
    "hinglish",
    "en",
    "mixed",
}

EXPECTED_SEVERITY = {
    "low",
    "medium",
    "high",
    "critical",
}

EXPECTED_RISK = {
    "none",
    "property_damage",
    "traffic_disruption",
    "public_safety",
    "life_safety",
}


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
# TEXT NORMALIZATION
# ============================================================

def normalize_text(text):

    text = text.lower().strip()

    text = re.sub(
        r"\s+",
        " ",
        text,
    )

    text = re.sub(
        r"[^\w\s]",
        "",
        text,
    )

    return text


def text_skeleton(text):

    """
    Removes likely variable context terms.

    Helps identify template repetition.
    """

    text = text.lower()

    # Remove common location/context words
    context_patterns = [
        r"\bdelhi\b",
        r"\bnoida\b",
        r"\nghaziabad\b",
        r"\bghaziabad\b",
        r"\blucknow\b",
        r"\bbareilly\b",
        r"\bkanpur\b",
        r"\bagra\b",
        r"\bmeerut\b",
        r"\bjaipur\b",
        r"\bmumbai\b",
        r"\bpune\b",
        r"\bbengaluru\b",
        r"\bhyderabad\b",
        r"\bmain road\b",
        r"\bhighway\b",
        r"\broad\b",
        r"\bchowk\b",
        r"\bmarket\b",
        r"\broad\b",
    ]

    for pattern in context_patterns:

        text = re.sub(
            pattern,
            "<context>",
            text,
        )

    # Normalize numbers
    text = re.sub(
        r"\d+",
        "<number>",
        text,
    )

    # Normalize whitespace
    text = re.sub(
        r"\s+",
        " ",
        text,
    ).strip()

    return text


# ============================================================
# CATEGORY KEYWORD CHECK
# ============================================================

CATEGORY_KEYWORDS = {

    "open_damaged_manhole": [
        "manhole",
        "sewer",
        "drain",
        "khula",
        "gaddha",
        "open",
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
        "sewer",
        "drain",
        "waste",
        "cleaning",
        "road",
    ],
}


# ============================================================
# SEVERITY / RISK LOGIC CHECK
# ============================================================

def expected_severity_risk(category, text):

    text_lower = text.lower()

    critical_terms = [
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

    high_terms = [
        "danger",
        "risk",
        "hazard",
        "unsafe",
        "blocked",
        "major",
        "serious",
        "heavy",
    ]

    has_critical = any(
        term in text_lower
        for term in critical_terms
    )

    has_high = any(
        term in text_lower
        for term in high_terms
    )

    if category == "open_damaged_manhole":

        if has_critical:
            return {"critical", "life_safety"}

        return {
            "high",
            "public_safety",
        }

    if category == "damaged_missing_road_sign":

        if has_critical:
            return {
                "critical",
                "life_safety",
            }

        if has_high:
            return {
                "high",
                "public_safety",
            }

        return {
            "medium",
            "traffic_disruption",
        }

    if category == "road_waterlogging":

        if has_critical:
            return {
                "critical",
                "life_safety",
            }

        if has_high:
            return {
                "high",
                "public_safety",
            }

        return {
            "medium",
            "traffic_disruption",
        }

    if category == "other_civic_issue":

        return {
            "low",
            "none",
        }

    return set()


# ============================================================
# MAIN AUDIT
# ============================================================

def main():

    print(
        "--- CVKI NLP Dataset Authenticity Audit ---"
    )

    print(
        f"Dataset: {DATASET_PATH}"
    )

    records = load_dataset()

    print(
        f"\nTotal records: {len(records)}"
    )

    # --------------------------------------------------------
    # 1. Exact duplicate texts
    # --------------------------------------------------------

    normalized_texts = [
        normalize_text(r["text"])
        for r in records
    ]

    text_counts = Counter(
        normalized_texts
    )

    exact_duplicates = sum(
        count - 1
        for count in text_counts.values()
        if count > 1
    )

    print()
    print("Exact Duplicate Audit")
    print("---------------------")
    print(
        f"Duplicate text records: "
        f"{exact_duplicates}"
    )

    # --------------------------------------------------------
    # 2. Short texts
    # --------------------------------------------------------

    short_texts = [
        r
        for r in records
        if len(r["text"].strip()) < MIN_TEXT_LENGTH
    ]

    print()
    print("Text Length Audit")
    print("-----------------")
    print(
        f"Texts shorter than "
        f"{MIN_TEXT_LENGTH}: "
        f"{len(short_texts)}"
    )

    # --------------------------------------------------------
    # 3. Category consistency
    # --------------------------------------------------------

    category_issues = []

    for record in records:

        category = record["category"]
        text = record["text"].lower()

        keywords = CATEGORY_KEYWORDS.get(
            category,
            [],
        )

        if not any(
            keyword in text
            for keyword in keywords
        ):

            category_issues.append(
                record
            )

    print()
    print("Category Semantic Indicator Audit")
    print("---------------------------------")
    print(
        f"Records with no category "
        f"keyword indicator: "
        f"{len(category_issues)}"
    )

    # --------------------------------------------------------
    # 4. Language distribution
    # --------------------------------------------------------

    language_counts = Counter(
        r["language"]
        for r in records
    )

    print()
    print("Language Audit")
    print("--------------")

    for language, count in sorted(
        language_counts.items()
    ):
        print(
            f"{language}: {count}"
        )

    # --------------------------------------------------------
    # 5. Entity consistency
    # --------------------------------------------------------

    entity_issues = []

    for record in records:

        text = record["text"].lower()

        entities = record.get(
            "entities",
            {},
        )

        for entity_type in [
            "location",
            "road",
            "landmark",
        ]:

            for entity in entities.get(
                entity_type,
                [],
            ):

                if (
                    isinstance(entity, str)
                    and entity.strip()
                    and entity.lower()
                    not in text
                ):

                    entity_issues.append(
                        (
                            record["id"],
                            entity_type,
                            entity,
                        )
                    )

    print()
    print("Entity Consistency Audit")
    print("------------------------")
    print(
        f"Entity values not found "
        f"literally in text: "
        f"{len(entity_issues)}"
    )

    # --------------------------------------------------------
    # 6. Severity / risk consistency
    # --------------------------------------------------------

    severity_risk_issues = []

    for record in records:

        expected = expected_severity_risk(
            record["category"],
            record["text"],
        )

        actual = {
            record["severity"],
            record["risk"],
        }

        # This is only a warning indicator.
        # Synthetic datasets can intentionally
        # encode labels without explicit keywords.

        if expected and not actual.intersection(
            expected
        ):

            severity_risk_issues.append(
                record
            )

    print()
    print("Severity/Risk Consistency Audit")
    print("--------------------------------")
    print(
        f"Potential mismatches: "
        f"{len(severity_risk_issues)}"
    )

    # --------------------------------------------------------
    # 7. Template skeleton repetition
    # --------------------------------------------------------

    skeleton_counts = Counter(
        text_skeleton(r["text"])
        for r in records
    )

    repeated_skeletons = {
        skeleton: count
        for skeleton, count
        in skeleton_counts.items()
        if count > 1
    }

    repeated_records = sum(
        count
        for count in repeated_skeletons.values()
    )

    print()
    print("Template Repetition Audit")
    print("-------------------------")
    print(
        f"Unique text skeletons: "
        f"{len(skeleton_counts)}"
    )

    print(
        f"Repeated skeleton patterns: "
        f"{len(repeated_skeletons)}"
    )

    print(
        f"Records belonging to repeated "
        f"skeletons: {repeated_records}"
    )

    # --------------------------------------------------------
    # 8. Near duplicate sampling
    # --------------------------------------------------------

    print()
    print("Near-Duplicate Audit")
    print("--------------------")

    # Compare only normalized unique texts.
    # Limit comparisons to avoid O(n²) explosion.

    unique_texts = list(
        dict.fromkeys(normalized_texts)
    )

    near_duplicate_pairs = []

    # Compare texts of similar length.
    for i in range(len(unique_texts)):

        text_a = unique_texts[i]

        for j in range(i + 1, len(unique_texts)):

            text_b = unique_texts[j]

            if abs(
                len(text_a) - len(text_b)
            ) > 20:
                continue

            ratio = SequenceMatcher(
                None,
                text_a,
                text_b,
            ).ratio()

            if ratio >= NEAR_DUPLICATE_THRESHOLD:

                near_duplicate_pairs.append(
                    (
                        ratio,
                        text_a,
                        text_b,
                    )
                )

                if len(
                    near_duplicate_pairs
                ) >= 100:

                    break

        if len(
            near_duplicate_pairs
        ) >= 100:

            break

    print(
        f"Near-duplicate pairs found "
        f"(threshold {NEAR_DUPLICATE_THRESHOLD}): "
        f"{len(near_duplicate_pairs)}"
    )

    # --------------------------------------------------------
    # 9. Overall assessment
    # --------------------------------------------------------

    print()
    print("=" * 60)
    print("AUTHENTICITY AUDIT SUMMARY")
    print("=" * 60)

    print(
        f"Exact duplicates       : "
        f"{exact_duplicates}"
    )

    print(
        f"Short texts            : "
        f"{len(short_texts)}"
    )

    print(
        f"Category indicators    : "
        f"{len(category_issues)} potential issues"
    )

    print(
        f"Entity mismatches      : "
        f"{len(entity_issues)}"
    )

    print(
        f"Severity/risk warnings : "
        f"{len(severity_risk_issues)}"
    )

    print(
        f"Repeated skeletons     : "
        f"{len(repeated_skeletons)}"
    )

    print(
        f"Near-duplicate pairs   : "
        f"{len(near_duplicate_pairs)}"
    )

    print()
    print(
        "IMPORTANT:"
    )
    print(
        "This audit cannot prove that the dataset "
        "contains real human-written complaints."
    )
    print(
        "It can detect structural, linguistic, "
        "semantic and template-related quality risks."
    )

    print()
    print(
        "Authenticity audit completed."
    )


if __name__ == "__main__":
    main()