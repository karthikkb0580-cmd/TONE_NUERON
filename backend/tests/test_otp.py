import re

import pytest
from fastapi import HTTPException
from sqlalchemy import select

from backend.app.models.user import User
from backend.app.models.email_otp import EmailOTP
from backend.app.memory.otp_config import get_otp_settings
from backend.app.services import otp_service
from backend.app.services.otp_service import (
    create_email_otp,
    verify_email_otp,
)


def create_test_user(db, email="otp@example.com"):
    user = User(
        email=email,
        username=email.split("@")[0],
        password_hash="test-password-hash",
        is_active=True,
        is_verified=False,
    )

    db.add(user)
    db.flush()

    return user


def capture_email(monkeypatch):
    sent_emails = []

    def fake_send(recipient_email, otp):
        sent_emails.append({
            "email": recipient_email,
            "otp": otp,
        })

    monkeypatch.setattr(
        otp_service,
        "send_verification_email",
        fake_send,
    )

    return sent_emails


def wrong_code(otp):
    return str((int(otp) + 1) % (10 ** len(otp))).zfill(len(otp))


def test_create_email_otp(db_session, monkeypatch):
    sent = capture_email(monkeypatch)
    user = create_test_user(db_session)

    create_email_otp(db_session, user)

    assert len(sent) == 1
    assert sent[0]["email"] == user.email

    length = get_otp_settings().otp_length

    assert re.fullmatch(
        rf"\d{{{length}}}",
        sent[0]["otp"],
    )

    assert db_session.scalar(
        select(EmailOTP).where(
            EmailOTP.user_id == user.id
        )
    ) is None


def test_verify_correct_otp(db_session, monkeypatch):
    sent = capture_email(monkeypatch)
    user = create_test_user(db_session)

    create_email_otp(db_session, user)

    verify_email_otp(
        db_session,
        user,
        sent[0]["otp"],
    )

    assert user.is_verified is True


def test_verify_incorrect_otp(db_session, monkeypatch):
    sent = capture_email(monkeypatch)
    user = create_test_user(db_session)

    create_email_otp(db_session, user)

    with pytest.raises(HTTPException) as exc:
        verify_email_otp(
            db_session,
            user,
            wrong_code(sent[0]["otp"]),
        )

    assert exc.value.status_code == 400
    assert user.is_verified is False

    verify_email_otp(
        db_session,
        user,
        sent[0]["otp"],
    )

    assert user.is_verified is True


def test_missing_otp(db_session):
    user = create_test_user(db_session)

    with pytest.raises(HTTPException) as exc:
        verify_email_otp(
            db_session,
            user,
            "123456",
        )

    assert exc.value.status_code == 400
    assert user.is_verified is False


def test_maximum_otp_attempts(db_session, monkeypatch):
    sent = capture_email(monkeypatch)
    user = create_test_user(db_session)

    create_email_otp(db_session, user)

    for _ in range(get_otp_settings().otp_max_attempts):
        with pytest.raises(HTTPException) as exc:
            verify_email_otp(
                db_session,
                user,
                wrong_code(sent[0]["otp"]),
            )

        assert exc.value.status_code in (400, 429)

    with pytest.raises(HTTPException) as exc:
        verify_email_otp(
            db_session,
            user,
            sent[0]["otp"],
        )

    assert exc.value.status_code in (400, 429)
    assert user.is_verified is False


def test_otp_resend_cooldown(db_session, monkeypatch):
    sent = capture_email(monkeypatch)
    user = create_test_user(db_session)

    create_email_otp(db_session, user)

    with pytest.raises(HTTPException) as exc:
        create_email_otp(db_session, user)

    assert exc.value.status_code == 429
    assert len(sent) == 1


def test_otp_account_isolation(db_session, monkeypatch):
    sent = capture_email(monkeypatch)

    first = create_test_user(
        db_session,
        "first@example.com",
    )

    second = create_test_user(
        db_session,
        "second@example.com",
    )

    create_email_otp(db_session, first)

    with pytest.raises(HTTPException) as exc:
        verify_email_otp(
            db_session,
            second,
            sent[0]["otp"],
        )

    assert exc.value.status_code == 400
    assert second.is_verified is False

    verify_email_otp(
        db_session,
        first,
        sent[0]["otp"],
    )

    assert first.is_verified is True
