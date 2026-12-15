import sys
from threading import Lock
from pathlib import Path

from app.schemas.nlp import NLPAnalysisRequest, NLPAnalysisResponse
from app.core.config import settings


# Make the project root importable when FastAPI is started from backend/.
PROJECT_ROOT = Path(__file__).resolve().parents[3]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

_intelligence = None
_inference_lock = Lock()

def _get_complaint_intelligence():
    """Load the fine-tuned model once per backend process."""
    global _intelligence
    if _intelligence is None:
        from ai.nlp.service.complaint_intelligence import ComplaintIntelligence

        _intelligence = ComplaintIntelligence()
    return _intelligence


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

    if not text or not settings.NLP_ENABLED:
        nlp_status = "insufficient_input" if not text else "unavailable"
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
            explanation="No complaint text was provided." if not text else "MuRIL is unavailable on this deployment.",
            approach=nlp_status,
            category_margin=0.0,
            severity=None,
            severity_confidence=None,
            severity_margin=None,
            risk=None,
            risk_confidence=None,
            risk_margin=None,
            nlp_status=nlp_status,
            model=None,
        )

    with _inference_lock:
        result = _get_complaint_intelligence().analyze(text=text, language=language)

    category = result["category"]
    severity = result["severity"]
    risk = result["risk"]
    # Conservative advisory display limits pending calibration on held-out data.
    uncertain = any(
        result[f"{head}_confidence"] < 0.55 or result[f"{head}_margin"] < 0.12
        for head in ("category", "severity", "risk")
    )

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
        severity_signals=[] if uncertain else [f"model_prediction:severity={severity}"],
        risk_signals=[] if uncertain else [f"model_prediction:risk={risk}"],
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
        nlp_status="uncertain" if uncertain else result["nlp_status"],
        model=result["model"],
    )
