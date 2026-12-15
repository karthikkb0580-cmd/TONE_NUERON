import asyncio

from uuid import uuid4

from fastapi import HTTPException

from backend.app.schemas.ai import AIResponse

from backend.app.schemas.communication import (
    CommunicationContext,
    CommunicationRequest,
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

from backend.app.intelligence.orchestrator import (
    analyze_communication,
)


def test_email_masking():

    result = mask_pii(
        "Contact example@gmail.com"
    )

    assert "example@gmail.com" not in result.masked_text

    assert "[EMAIL]" in result.masked_text

    assert result.detected_entities["EMAIL"] == 1


def test_secret_masking():

    result = mask_pii(
        "password: hello123"
    )

    assert "hello123" not in result.masked_text

    assert "[SECRET]" in result.masked_text


def test_low_risk():

    result = assess_risk(
        text="Please review the report.",
        toxicity_score=0.02,
        context=CommunicationContext(),
    )

    assert result.level == "low"


def test_condescending_language():

    result = assess_risk(
        text="As I already explained, read it properly.",
        toxicity_score=0.10,
        context=CommunicationContext(
            relationship="client",
            formality="formal",
        ),
    )

    assert result.level == "medium"

    assert (
        "condescending_language"
        in result.rudeness_indicators
    )


def test_sensitive_topic_not_automatically_rude():

    result = assess_risk(
        text="Please confirm the salary details.",
        toxicity_score=0.01,
        context=CommunicationContext(),
    )

    assert result.level == "low"

    assert "employment" in result.sensitivity_indicators


def test_high_risk():

    result = assess_risk(
        text="You are an idiot.",
        toxicity_score=0.95,
        context=CommunicationContext(),
    )

    assert result.level == "high"


def test_email_hold_simulation():

    risk = assess_risk(
        text="You are an idiot.",
        toxicity_score=0.95,
        context=CommunicationContext(),
    )

    result = evaluate_policy(
        "email",
        risk,
        simulate_gate=True,
    )

    assert result["action"] == "hold"

    assert result["mascot_expression"] == "alert"


def test_no_real_hold_by_default():

    risk = assess_risk(
        text="You are an idiot.",
        toxicity_score=0.95,
        context=CommunicationContext(),
    )

    result = evaluate_policy(
        "email",
        risk,
    )

    assert result["action"] == "suggest"


def test_meeting_never_blocks():

    risk = assess_risk(
        text="You are an idiot.",
        toxicity_score=0.95,
        context=CommunicationContext(),
    )

    result = evaluate_policy(
        "meeting",
        risk,
        simulate_gate=True,
    )

    assert result["action"] == "suggest"


def test_unknown_risk():

    result = assess_risk(
        text="Hello",
        toxicity_score=None,
        context=CommunicationContext(),
    )

    assert result.level == "unknown"


def test_orchestrator_masks_before_inference():

    async def fake_inference(data):

        assert "example@gmail.com" not in data.text

        assert "[EMAIL]" in data.text

        return AIResponse(
            feature="toxicity",
            toxicity_score=0.02,
            model_name="mock-test-model",
        )

    result = asyncio.run(
        analyze_communication(
            user_id=uuid4(),
            request=CommunicationRequest(
                channel="email",
                text="Please contact example@gmail.com",
                consent=True,
            ),
            infer=fake_inference,
        )
    )

    assert result.status == "completed"

    assert result.privacy_entities["EMAIL"] == 1

    assert result.action == "allow"


def test_orchestrator_model_unavailable():

    async def fake_inference(data):

        raise HTTPException(
            status_code=503,
            detail="Unavailable",
        )

    result = asyncio.run(
        analyze_communication(
            user_id=uuid4(),
            request=CommunicationRequest(
                text="Please review the report.",
                consent=True,
            ),
            infer=fake_inference,
        )
    )

    assert result.status == "unavailable"

    assert result.risk.level == "unknown"

    assert result.action == "unavailable"