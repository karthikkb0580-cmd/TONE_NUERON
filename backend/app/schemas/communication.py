from typing import Literal
from datetime import datetime, timezone
from uuid import UUID, uuid4

from pydantic import BaseModel, ConfigDict, Field


Channel = Literal["email", "chat", "meeting", "playground"]

RiskLevel = Literal["low", "medium", "high", "unknown"]

PolicyAction = Literal["allow", "suggest", "hold", "unavailable"]


class CommunicationContext(BaseModel):

    model_config = ConfigDict(extra="forbid")

    relationship: Literal[
        "colleague",
        "manager",
        "client",
        "friend",
        "unknown",
    ] = "unknown"

    formality: Literal[
        "casual",
        "professional",
        "formal",
        "unknown",
    ] = "unknown"

    urgency: Literal[
        "low",
        "normal",
        "high",
    ] = "normal"


class CommunicationRequest(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )

    channel: Channel = "playground"

    text: str = Field(
        min_length=1,
        max_length=2000,
    )

    language: Literal["en"] = "en"

    context: CommunicationContext = Field(
        default_factory=CommunicationContext
    )

    consent: Literal[True]

    simulate_gate: bool = False


class CommunicationEvent(BaseModel):

    event_id: UUID = Field(default_factory=uuid4)

    sender_id: UUID

    channel: Channel

    text: str

    language: str

    context: CommunicationContext

    timestamp: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )


class PrivacyResult(BaseModel):

    masked_text: str

    detected_entities: dict[str, int]


class RiskAssessment(BaseModel):

    level: RiskLevel

    toxicity_score: float | None = Field(
        default=None,
        ge=0,
        le=1,
    )

    confidence: float | None = Field(
        default=None,
        ge=0,
        le=1,
    )

    tone_label: str

    rudeness_indicators: list[str] = Field(
        default_factory=list
    )

    sensitivity_indicators: list[str] = Field(
        default_factory=list
    )

    sarcasm_possibility: float | None = None

    reasons: list[str] = Field(default_factory=list)


class CommunicationResponse(BaseModel):

    event_id: UUID

    status: Literal["completed", "unavailable"]

    channel: Channel

    risk: RiskAssessment

    action: PolicyAction

    explanation: str

    suggestions: list[str] = Field(
        default_factory=list
    )

    privacy_entities: dict[str, int]

    model_name: str | None = None

    mascot_expression: Literal[
        "neutral",
        "happy",
        "thinking",
        "worried",
        "alert",
    ]

    processing_time_ms: int