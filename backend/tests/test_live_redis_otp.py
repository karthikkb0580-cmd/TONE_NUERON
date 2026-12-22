import os
import re
import time

import pytest
from fastapi import HTTPException
from redis import Redis

from backend.app.core.config import settings
from backend.app.memory.config import get_memory_settings
from backend.app.memory.otp_config import get_otp_settings
from backend.app.memory.otp_types import OTPPurpose
from backend.app.services import otp_service
from backend.app.services import password_reset_service
from backend.tests.test_otp import (
    create_test_user,
    capture_email,
    wrong_code,
)


@pytest.fixture
def redis_connection():
    url = os.environ.get("TONE_TEST_REDIS_URL")

    assert url
    assert url == str(settings.REDIS_URL)

    client = Redis.from_url(
        url,
        decode_responses=True,
    )

    assert client.ping()

    try:
        yield client
    finally:
        client.close()


def challenge_key(user, purpose):
    prefix = get_memory_settings().memory_key_prefix

    scope = f"{user.id}:{purpose.value}"

    return f"{prefix}:otp:{{{scope}}}:challenge"


def test_live_otp_hmac_storage(
    db_session,
    monkeypatch,
    redis_connection,
):
    sent = capture_email(monkeypatch)
    user = create_test_user(db_session)

    otp_service.create_email_otp(db_session, user)

    key = challenge_key(
        user,
        OTPPurpose.EMAIL_VERIFICATION,
    )

    stored = redis_connection.hgetall(key)

    assert stored
    assert "otp" not in stored
    assert "code" not in stored
    assert re.fullmatch(
        r"[a-f0-9]{64}",
        stored["digest"],
    )
    assert re.fullmatch(
        r"[a-f0-9]{32}",
        stored["challenge_id"],
    )
    assert stored["digest"] != sent[0]["otp"]
    assert sent[0]["otp"] not in stored.values()


def test_live_otp_configured_ttl(
    db_session,
    monkeypatch,
    redis_connection,
):
    capture_email(monkeypatch)
    user = create_test_user(db_session)

    otp_service.create_email_otp(db_session, user)

    key = challenge_key(
        user,
        OTPPurpose.EMAIL_VERIFICATION,
    )

    ttl = redis_connection.ttl(key)

    assert 0 < ttl <= get_otp_settings().memory_otp_ttl


def test_live_otp_expiration(
    db_session,
    monkeypatch,
    redis_connection,
):
    sent = capture_email(monkeypatch)
    user = create_test_user(db_session)

    otp_service.create_email_otp(db_session, user)

    key = challenge_key(
        user,
        OTPPurpose.EMAIL_VERIFICATION,
    )

    assert redis_connection.pexpire(key, 100)

    deadline = time.monotonic() + 3

    while redis_connection.exists(key):
        assert time.monotonic() < deadline
        time.sleep(0.02)

    with pytest.raises(HTTPException) as exc:
        otp_service.verify_email_otp(
            db_session,
            user,
            sent[0]["otp"],
        )

    assert exc.value.status_code == 400
    assert user.is_verified is False


def test_live_otp_atomic_consumption(
    db_session,
    monkeypatch,
    redis_connection,
):
    sent = capture_email(monkeypatch)
    user = create_test_user(db_session)

    otp_service.create_email_otp(db_session, user)

    key = challenge_key(
        user,
        OTPPurpose.EMAIL_VERIFICATION,
    )

    assert redis_connection.exists(key)

    otp_service.verify_email_otp(
        db_session,
        user,
        sent[0]["otp"],
    )

    assert user.is_verified is True
    assert not redis_connection.exists(key)


def test_live_otp_failed_attempt_preserves_challenge(
    db_session,
    monkeypatch,
    redis_connection,
):
    sent = capture_email(monkeypatch)
    user = create_test_user(db_session)

    otp_service.create_email_otp(db_session, user)

    key = challenge_key(
        user,
        OTPPurpose.EMAIL_VERIFICATION,
    )

    with pytest.raises(HTTPException) as exc:
        otp_service.verify_email_otp(
            db_session,
            user,
            wrong_code(sent[0]["otp"]),
        )

    assert exc.value.status_code == 400
    assert redis_connection.exists(key)
    assert int(redis_connection.hget(key, "attempts")) == 1


def test_live_otp_purpose_isolation(
    db_session,
    monkeypatch,
    redis_connection,
):
    sent = capture_email(monkeypatch)
    user = create_test_user(db_session)

    otp_service.create_email_otp(db_session, user)

    user.is_verified = True
    db_session.commit()

    with pytest.raises(HTTPException) as exc:
        password_reset_service.reset_password(
            db_session,
            user,
            sent[0]["otp"],
            "NewPassword123!",
        )

    assert exc.value.status_code == 400

    key = challenge_key(
        user,
        OTPPurpose.EMAIL_VERIFICATION,
    )

    assert redis_connection.exists(key)


def test_live_delivery_failure_revokes_challenge(
    db_session,
    monkeypatch,
    redis_connection,
):
    user = create_test_user(db_session)

    db_session.commit()

    def failed_delivery(recipient_email, otp):
        raise HTTPException(
            status_code=503,
            detail="Email provider unavailable.",
        )

    monkeypatch.setattr(
        otp_service,
        "send_verification_email",
        failed_delivery,
    )

    with pytest.raises(HTTPException) as exc:
        otp_service.create_email_otp(
            db_session,
            user,
        )

    assert exc.value.status_code == 503

    key = challenge_key(
        user,
        OTPPurpose.EMAIL_VERIFICATION,
    )

    assert not redis_connection.exists(key)

    sent = capture_email(monkeypatch)

    otp_service.create_email_otp(db_session, user)

    assert len(sent) == 1
    assert redis_connection.exists(key)
