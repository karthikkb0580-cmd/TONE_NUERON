import re

from pathlib import Path
from functools import lru_cache

import yaml

from backend.app.schemas.communication import (
    RiskAssessment,
    CommunicationContext,
)


CONFIG_PATH = (
    Path(__file__).parent
    / "configs"
    / "policy.yaml"
)


@lru_cache(maxsize=1)
def load_policy():

    with CONFIG_PATH.open(
        "r",
        encoding="utf-8",
    ) as file:

        return yaml.safe_load(file)


RUDENESS_PATTERNS = {
    "condescending_language": (
        r"\b(?:as i already explained|"
        r"read it properly|"
        r"you should know this|"
        r"how many times)\b"
    ),
    "accusatory_language": (
        r"\b(?:your fault|"
        r"you always fail|"
        r"you never listen)\b"
    ),
    "dismissive_language": (
        r"\b(?:i don't care|"
        r"whatever|"
        r"not my problem|"
        r"shut up)\b"
    ),
    "personal_insult": (
        r"\b(?:you are|you're|you sound)\s+"
        r"(?:an?\s+)?"
        r"(?:idiot|stupid|useless|incompetent)\b"
    ),
    "impatient_language": (
        r"\b(?:do it now|"
        r"stop wasting time|"
        r"why haven't you)\b"
    ),
}


SENSITIVITY_PATTERNS = {
    "employment": (
        r"\b(?:termination|"
        r"fired|"
        r"salary|"
        r"resignation|"
        r"layoff)\b"
    ),
    "financial": (
        r"\b(?:payment|"
        r"invoice|"
        r"refund|"
        r"bank account)\b"
    ),
    "confidentiality": (
        r"\b(?:confidential|"
        r"restricted information|"
        r"private document)\b"
    ),
    "health": (
        r"\b(?:medical|"
        r"hospital|"
        r"diagnosis|"
        r"illness)\b"
    ),
}


def detect_patterns(
    text: str,
    patterns: dict[str, str],
) -> list[str]:

    return [
        label
        for label, pattern in patterns.items()
        if re.search(
            pattern,
            text,
            flags=re.IGNORECASE,
        )
    ]


def assess_risk(
    text: str,
    toxicity_score: float | None,
    context: CommunicationContext,
) -> RiskAssessment:

    if toxicity_score is None:

        return RiskAssessment(
            level="unknown",
            tone_label="unknown",
            reasons=["ML inference is unavailable."],
        )

    policy = load_policy()

    medium = policy["thresholds"]["toxicity_medium"]

    high = policy["thresholds"]["toxicity_high"]

    rudeness = detect_patterns(
        text,
        RUDENESS_PATTERNS,
    )

    sensitivity = detect_patterns(
        text,
        SENSITIVITY_PATTERNS,
    )

    reasons = []

    formal_context = (
        context.formality == "formal"
        or context.relationship == "client"
    )

    if toxicity_score >= high:

        reasons.append(
            "The toxicity model returned a high score."
        )

    elif toxicity_score >= medium:

        reasons.append(
            "The toxicity model returned an elevated score."
        )

    if rudeness:

        reasons.append(
            "Potentially impolite wording was detected."
        )

    if sensitivity:

        reasons.append(
            "The message contains a potentially sensitive topic."
        )

    if formal_context and rudeness:

        reasons.append(
            "The wording may be unsuitable for the selected "
            "professional context."
        )

        classification = policy.get(
        "risk_classification",
        {},
    )

    high_risk_policy = classification.get(
        "high_risk",
        {},
    )

    require_corroboration = high_risk_policy.get(
        "require_linguistic_corroboration",
        True,
    )

    corroborating_indicators = set(
        high_risk_policy.get(
            "corroborating_indicators",
            ["personal_insult"],
        )
    )

    has_corroboration = bool(
        corroborating_indicators.intersection(rudeness)
    )

    is_high_risk = (
        toxicity_score >= high
        and (
            not require_corroboration
            or has_corroboration
        )
    )

    if is_high_risk:
        level = "high"
        tone = "potentially_hostile"

    elif toxicity_score >= medium or rudeness:
        level = "medium"
        tone = "potentially_blunt"

    else:
        level = "low"
        tone = "no_clear_tone_issue"

    if not reasons:

        reasons.append(
            "No clear communication risk was detected."
        )

    return RiskAssessment(
        level=level,
        toxicity_score=round(toxicity_score, 4),
        confidence=None,
        tone_label=tone,
        rudeness_indicators=rudeness,
        sensitivity_indicators=sensitivity,
        sarcasm_possibility=None,
        reasons=reasons,
    )