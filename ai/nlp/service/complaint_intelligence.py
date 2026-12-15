from typing import Any, Dict

from ai.nlp.inference.muril_inference import MuRILInference


class ComplaintIntelligence:
    """CVKI complaint analysis using the fine-tuned MuRIL classifier."""

    SUPPORTED_LANGUAGES = {"hi", "hinglish", "en", "mixed", "unknown"}

    SUPPORTED_CATEGORIES = {
        "open_damaged_manhole",
        "damaged_missing_road_sign",
        "road_waterlogging",
        "other_civic_issue",
    }

    def __init__(self) -> None:
        self.inference = MuRILInference()

    def analyze(
        self,
        text: str,
        language: str = "unknown",
    ) -> Dict[str, Any]:
        if not isinstance(text, str):
            raise TypeError("Complaint text must be a string")

        if not text.strip():
            raise ValueError("Complaint text cannot be empty")

        result = self.inference.analyze(text)

        return {
            "text": text,
            "language": language,
            "category": result["category"],
            "category_confidence": result["category_confidence"],
            "category_margin": result["category_margin"],
            "severity": result["severity"],
            "severity_confidence": result["severity_confidence"],
            "severity_margin": result["severity_margin"],
            "risk": result["risk"],
            "risk_confidence": result["risk_confidence"],
            "risk_margin": result["risk_margin"],
            "entities": {
                "location": [],
                "road": [],
                "landmark": [],
            },
            "nlp_status": result["nlp_status"],
            "model": result["model"],
        }


def main() -> None:
    service = ComplaintIntelligence()

    complaints = [
        (
            "Road par ek bada khula manhole hai jisme koi bhi gir sakta hai.",
            "hinglish",
        ),
        (
            "Heavy rain ke baad road par bahut zyada paani bhar gaya hai.",
            "hinglish",
        ),
    ]

    for text, language in complaints:
        print("\nComplaint:", text)
        print(service.analyze(text, language))


if __name__ == "__main__":
    main()
