from time import perf_counter
from uuid import UUID

from fastapi import HTTPException

from backend.app.schemas.ai import MLRequest

from backend.app.schemas.communication import (
    CommunicationRequest,
    CommunicationResponse,
    CommunicationEvent,
)

from backend.app.intelligence.privacy_guard import (
    mask_pii,
)

from backend.app.intelligence.risk_engine import (
    assess_risk,
)

from backend.app.intelligence.policy_engine import (
    evaluate_policy,
)


def generate_suggestions(risk) -> list[str]:

    suggestions = []

    indicators = risk.rudeness_indicators

    if "condescending_language" in indicators:

        suggestions.append(
            "Avoid wording that questions the recipient's competence."
        )

    if "accusatory_language" in indicators:

        suggestions.append(
            "Focus on the issue rather than assigning personal blame."
        )

    if "dismissive_language" in indicators:

        suggestions.append(
            "Acknowledge the recipient's concern before responding."
        )

    if "personal_insult" in indicators:

        suggestions.append(
            "Remove personal insults while preserving your concern."
        )

    if "impatient_language" in indicators:

        suggestions.append(
            "State the deadline clearly without unnecessary hostility."
        )

    if risk.sensitivity_indicators:

        suggestions.append(
            "Check whether this sensitive topic requires additional care."
        )

    if risk.level in (
        "medium",
        "high",
    ) and not suggestions:

        suggestions.append(
            "Review the wording while preserving your original intention."
        )

    return suggestions


async def analyze_communication(
    user_id: UUID,
    request: CommunicationRequest,
    infer,
) -> CommunicationResponse:

    started = perf_counter()

    event = CommunicationEvent(
        sender_id=user_id,
        channel=request.channel,
        text=request.text,
        language=request.language,
        context=request.context,
    )

    privacy = mask_pii(
        event.text
    )

    model_name = None

    toxicity_score = None

    try:

        prediction = await infer(
            MLRequest(
                feature="toxicity",
                text=privacy.masked_text,
                language=event.language,
            )
        )

        toxicity_score = prediction.toxicity_score

        model_name = prediction.model_name

    except HTTPException:

        pass

    risk = assess_risk(
        text=privacy.masked_text,
        toxicity_score=toxicity_score,
        context=event.context,
    )

    policy = evaluate_policy(
        channel=event.channel,
        risk=risk,
        simulate_gate=request.simulate_gate,
    )

    suggestions = generate_suggestions(
        risk
    )

    return CommunicationResponse(
        event_id=event.event_id,
        status=(
            "unavailable"
            if risk.level == "unknown"
            else "completed"
        ),
        channel=event.channel,
        risk=risk,
        action=policy["action"],
        explanation=policy["explanation"],
        suggestions=suggestions,
        privacy_entities=privacy.detected_entities,
        model_name=model_name,
        mascot_expression=policy["mascot_expression"],
        processing_time_ms=int(
            (perf_counter() - started) * 1000
        ),
    )