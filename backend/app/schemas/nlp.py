from typing import Any, Literal, Optional

from pydantic import BaseModel, Field


Language = Literal["en", "hi", "hinglish"]

CivicIssueCategory = Literal[
    "open_damaged_manhole",
    "damaged_missing_road_sign",
    "road_waterlogging",
    "other_civic_issue",
]


class ExtractedEntity(BaseModel):
    name: str
    type: str
    source: Literal["text"] = "text"


class NLPAnalysisRequest(BaseModel):
    title: str = Field(default="", max_length=250)
    description: str = Field(default="", max_length=5000)
    language: Optional[Language] = None
    issue_class: Optional[str] = None
    location_context: Optional[dict[str, Any]] = None
    authority_context: Optional[dict[str, Any]] = None


class NLPAnalysisResponse(BaseModel):
    # Existing API fields retained for compatibility
    detected_language: str
    issue_category: str
    issue_confidence: float = Field(ge=0.0, le=1.0)
    issue_keywords: list[str] = Field(default_factory=list)
    severity_signals: list[str] = Field(default_factory=list)
    risk_signals: list[str] = Field(default_factory=list)
    extracted_entities: list[ExtractedEntity] = Field(default_factory=list)
    normalized_summary: str
    confidence: float = Field(ge=0.0, le=1.0)
    explanation: str
    approach: str = "fine_tuned_muril_multitask"

    # Fine-tuned MuRIL prediction details
    category_margin: float = Field(default=0.0, ge=0.0, le=1.0)

    severity: Optional[str] = None
    severity_confidence: Optional[float] = Field(
        default=None, ge=0.0, le=1.0
    )
    severity_margin: Optional[float] = Field(
        default=None, ge=0.0, le=1.0
    )

    risk: Optional[str] = None
    risk_confidence: Optional[float] = Field(
        default=None, ge=0.0, le=1.0
    )
    risk_margin: Optional[float] = Field(
        default=None, ge=0.0, le=1.0
    )

    nlp_status: str = "fine_tuned"
    model: Optional[str] = None
