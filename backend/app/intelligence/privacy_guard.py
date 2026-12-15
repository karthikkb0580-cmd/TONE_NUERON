import re

from backend.app.schemas.communication import PrivacyResult


PATTERNS = (
    (
        "SECRET",
        re.compile(
            r"\b(?:password|passwd|api[_ -]?key|secret|token)"
            r"\s*[:=]\s*[^\s,;]+",
            re.IGNORECASE,
        ),
    ),
    (
        "EMAIL",
        re.compile(
            r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"
        ),
    ),
    (
        "CARD",
        re.compile(
            r"(?<!\d)(?:\d[ -]?){12,18}\d(?!\d)"
        ),
    ),
    (
        "PHONE",
        re.compile(
            r"(?<!\w)(?:\+\d{1,3}[\s-]?)?"
            r"(?:\d[\s-]?){9,11}\d(?!\w)"
        ),
    ),
    (
        "IP_ADDRESS",
        re.compile(
            r"\b(?:\d{1,3}\.){3}\d{1,3}\b"
        ),
    ),
)


def mask_pii(text: str) -> PrivacyResult:

    masked_text = text

    detected_entities = {}

    for entity, pattern in PATTERNS:

        masked_text, count = pattern.subn(
            f"[{entity}]",
            masked_text,
        )

        if count:

            detected_entities[entity] = count

    return PrivacyResult(
        masked_text=masked_text,
        detected_entities=detected_entities,
    )