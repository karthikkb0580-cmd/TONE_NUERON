from datetime import datetime, timedelta, timezone
from unittest.mock import MagicMock
from uuid import uuid4

import jwt
import pytest

from fastapi import HTTPException
from fastapi.security import HTTPAuthorizationCredentials

from backend.app.api.auth import get_current_session
from backend.app.core.config import settings

@pytest.fixture
def claims():
    now = datetime.now(timezone.utc)

    return {
        "sub": str(uuid4()),
        "sid": str(uuid4()),
        "type": "access",
        "iat": now,
        "exp": now + timedelta(minutes=5),
    }

def encode_token(claims, secret=None):
    return jwt.encode(
        claims,
        secret or settings.JWT_SECRET_KEY,
        algorithm=settings.JWT_ALGORITHM,
    )

def credentials(token):
    return HTTPAuthorizationCredentials(
        scheme="Bearer",
        credentials=token,
    )

def assert_rejected(token):
    db = MagicMock()

    with pytest.raises(HTTPException) as error:
        get_current_session(
            credentials(token),
            db,
        )

    assert error.value.status_code == 401

    db.get.assert_not_called()

@pytest.mark.parametrize(
    "claim",
    ["exp", "iat", "sub", "sid", "type"],
)
def test_missing_required_claim(claims, claim):
    claims.pop(claim)

    assert_rejected(
        encode_token(claims)
    )

def test_expired_token(claims):
    claims["exp"] = datetime.now(
        timezone.utc
    ) - timedelta(minutes=1)

    assert_rejected(
        encode_token(claims)
    )

def test_future_issued_token(claims):
    claims["iat"] = datetime.now(
        timezone.utc
    ) + timedelta(minutes=10)

    assert_rejected(
        encode_token(claims)
    )

def test_forged_signature(claims):
    token = encode_token(
        claims,
        secret="untrusted-signing-key-" + uuid4().hex,
    )

    assert_rejected(token)

def test_invalid_token_type(claims):
    claims["type"] = "refresh"

    assert_rejected(
        encode_token(claims)
    )

@pytest.mark.parametrize(
    "claim",
    ["sub", "sid"],
)
def test_invalid_uuid(claims, claim):
    claims[claim] = "invalid-uuid"

    assert_rejected(
        encode_token(claims)
    )

def test_malformed_token():
    assert_rejected(
        "invalid.jwt.token"
    )