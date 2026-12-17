"""Bind an explicit coaching decision to one real, flagged Protect event."""

import hmac
from datetime import timedelta
from hashlib import sha256
from uuid import UUID

import jwt
from fastapi import HTTPException
from sqlalchemy import select

from backend.app.core.config import settings
from backend.app.models.coach import Lesson, MistakePattern, now
from backend.app.schemas.communication import (
    CommunicationRequest,
    CommunicationResponse,
)

from .settings import RULES

_KEY = hmac.digest(settings.JWT_SECRET_KEY.encode(), b"tone-neuron/coach/v1", sha256)


def fingerprint(event, text):
    return hmac.digest(_KEY, f"{event}:{text}".encode(), sha256).hex()


def receipt(user_id: UUID, draft: CommunicationRequest, result: CommunicationResponse):
    if result.status != "completed" or result.action not in ("hold", "suggest"):
        return None
    flags = result.risk.rudeness_indicators or ["elevated_score"]
    patterns = sorted(
        {RULES["flags"][flag] for flag in flags if flag in RULES["flags"]}
    )
    if not patterns:
        return None
    return jwt.encode(
        {
            "sub": str(user_id),
            "aud": "coach",
            "event": str(result.event_id),
            "digest": fingerprint(result.event_id, draft.text),
            "patterns": patterns,
            "exp": now() + timedelta(minutes=RULES["receipt_minutes"]),
        },
        _KEY,
        algorithm="HS256",
    )


def verify(user_id, feedback):
    try:
        data = jwt.decode(
            feedback.receipt, _KEY, algorithms=["HS256"], audience="coach"
        )
        if data["sub"] == str(user_id) and hmac.compare_digest(
            data["digest"], fingerprint(data["event"], feedback.text)
        ):
            return UUID(data["event"]), data["patterns"]
    except jwt.InvalidTokenError:
        pass
    raise HTTPException(422, "Invalid, expired or mismatched Protect receipt.")


def record(db, user_id, event_id, pattern, when):
    # The caller holds the profile row lock until both pattern and lesson commit.
    key = f"fix:{event_id}:{pattern}"
    existing = db.scalar(select(Lesson).filter_by(user_id=user_id, dedup_key=key))
    if existing:
        return existing, key
    row = db.scalar(select(MistakePattern).filter_by(user_id=user_id, pattern=pattern))
    if row is None:
        row = MistakePattern(user_id=user_id, pattern=pattern, count=0)
        db.add(row)
    row.count += 1
    row.last_seen = when
    db.flush()
    return None, key
