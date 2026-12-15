import sys
from functools import lru_cache
from pathlib import Path

from app.schemas.nlp import NLPAnalysisRequest, NLPAnalysisResponse


# Make the project root importable when FastAPI is started from backend/.
PROJECT_ROOT = Path(__file__).resolve().parents[3]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from ai.nlp.service.complaint_intelligence import ComplaintIntelligence


@lru_cache(maxsize=1)
def _get_complaint_intelligence() -> ComplaintIntelligence:
    """Load the fine-tuned model once per backend process."""
    return ComplaintIntelligence()


def analyze_complaint_text(
    request: NLPAnalysisRequest,
) -> NLPAnalysisResponse:
    """Analyze a complaint using the fine-tuned CVKI MuRIL model."""

    parts = [
        request.title.strip(),
        request.description.strip(),
    ]
    text = "\n".join(part for part in parts if part).strip()

    language = request.language or "unknown"

    if not text:
        return NLPAnalysisResponse(
            detected_language=language,
            issue_category="other_civic_issue",
            issue_confidence=0.0,
            issue_keywords=[],
            severity_signals=[],
            risk_signals=[],
            extracted_entities=[],
            normalized_summary="",
            confidence=0.0,
            explanation=(
                "No complaint text was provided. "
                "The fine-tuned MuRIL model was not called."
            ),
            approach="insufficient_input",
            category_margin=0.0,
            severity=None,
            severity_confidence=None,
            severity_margin=None,
            risk=None,
            risk_confidence=None,
            risk_margin=None,
            nlp_status="insufficient_input",
            model=None,
        )

    result = _get_complaint_intelligence().analyze(
        text=text,
        language=language,
    )

    category = result["category"]
    severity = result["severity"]
    risk = result["risk"]

    explanation = (
        "Fine-tuned MuRIL multitask classifier predictions: "
        f"category={category} "
        f"(confidence={result['category_confidence']:.4f}, "
        f"margin={result['category_margin']:.4f}); "
        f"severity={severity} "
        f"(confidence={result['severity_confidence']:.4f}, "
        f"margin={result['severity_margin']:.4f}); "
        f"risk={risk} "
        f"(confidence={result['risk_confidence']:.4f}, "
        f"margin={result['risk_margin']:.4f}). "
        "Scores are model probabilities, not guarantees of correctness. "
        "Language is supplied by the request when available; "
        "this model does not have a language-prediction head. "
        "Entity extraction is not provided by this model."
    )

    return NLPAnalysisResponse(
        detected_language=language,
        issue_category=category,
        issue_confidence=result["category_confidence"],
        issue_keywords=[],
        severity_signals=[f"model_prediction:severity={severity}"],
        risk_signals=[f"model_prediction:risk={risk}"],
        extracted_entities=[],
        normalized_summary=" ".join(text.split()),
        confidence=result["category_confidence"],
        explanation=explanation,
        approach="fine_tuned_muril_multitask",
        category_margin=result["category_margin"],
        severity=severity,
        severity_confidence=result["severity_confidence"],
        severity_margin=result["severity_margin"],
        risk=risk,
        risk_confidence=result["risk_confidence"],
        risk_margin=result["risk_margin"],
        nlp_status=result["nlp_status"],
        model=result["model"],
    )
