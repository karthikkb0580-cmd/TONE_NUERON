import pytest

from fastapi import HTTPException
from sqlalchemy import select

from backend.app.models.user import User
from backend.app.models.email_otp import EmailOTP
from backend.app.memory.otp_config import get_otp_settings
from backend.app.services import password_reset_service
from backend.app.services.password_reset_service import (
    create_password_reset_otp,
    reset_password,
)
from backend.app.services.auth_service import (
    hash_password,
    authenticate_user,
)


def wrong_code(otp):
    return str((int(otp) + 1) % (10 ** len(otp))).zfill(len(otp))


def create_test_user(db):
    user = User(
        email="reset@example.com",
        username="resetuser",
        password_hash=hash_password("OldPassword123!"),
        is_active=True,
        is_verified=True,
    )

    db.add(user)
    db.flush()

    return user


def prepare_reset(db, monkeypatch):
    sent = []

    monkeypatch.setattr(
        password_reset_service,
        "send_password_reset_email",
        lambda recipient_email, otp: sent.append({
            "email": recipient_email,
            "otp": otp,
        }),
    )

    user = create_test_user(db)

    create_password_reset_otp(db, user)

    return user, sent


def test_create_password_reset_otp(db_session, monkeypatch):
    user, sent = prepare_reset(
        db_session,
        monkeypatch,
    )

    assert len(sent) == 1
    assert sent[0]["email"] == user.email
    assert sent[0]["otp"].isdigit()
    assert len(sent[0]["otp"]) == get_otp_settings().otp_length

    assert db_session.scalar(
        select(EmailOTP).where(
            EmailOTP.user_id == user.id
        )
    ) is None


def test_verify_correct_otp_and_reset_password(
    db_session,
    monkeypatch,
):
    user, sent = prepare_reset(
        db_session,
        monkeypatch,
    )

    reset_password(
        db_session,
        user,
        sent[0]["otp"],
        "NewPassword123!",
    )

    with pytest.raises(HTTPException) as exc:
        authenticate_user(
            db_session,
            user.email,
            "OldPassword123!",
        )

    assert exc.value.status_code == 401

    authenticated = authenticate_user(
        db_session,
        user.email,
        "NewPassword123!",
    )

    assert authenticated.id == user.id


def test_verify_incorrect_reset_otp(
    db_session,
    monkeypatch,
):
    user, sent = prepare_reset(
        db_session,
        monkeypatch,
    )

    with pytest.raises(HTTPException) as exc:
        reset_password(
            db_session,
            user,
            wrong_code(sent[0]["otp"]),
            "NewPassword123!",
        )

    assert exc.value.status_code == 400

    assert authenticate_user(
        db_session,
        user.email,
        "OldPassword123!",
    ).id == user.id


def test_missing_reset_otp(db_session):
    user = create_test_user(db_session)

    with pytest.raises(HTTPException) as exc:
        reset_password(
            db_session,
            user,
            "123456",
            "NewPassword123!",
        )

    assert exc.value.status_code == 400


def test_maximum_reset_otp_attempts(
    db_session,
    monkeypatch,
):
    user, sent = prepare_reset(
        db_session,
        monkeypatch,
    )

    for _ in range(get_otp_settings().otp_max_attempts):
        with pytest.raises(HTTPException) as exc:
            reset_password(
                db_session,
                user,
                wrong_code(sent[0]["otp"]),
                "NewPassword123!",
            )

        assert exc.value.status_code in (400, 429)

    with pytest.raises(HTTPException) as exc:
        reset_password(
            db_session,
            user,
            sent[0]["otp"],
            "NewPassword123!",
        )

    assert exc.value.status_code in (400, 429)


def test_reset_otp_resend_cooldown(
    db_session,
    monkeypatch,
):
    user, sent = prepare_reset(
        db_session,
        monkeypatch,
    )

    with pytest.raises(HTTPException) as exc:
        create_password_reset_otp(
            db_session,
            user,
        )

    assert exc.value.status_code == 429
    assert len(sent) == 1


def test_reset_otp_cannot_be_reused(
    db_session,
    monkeypatch,
):
    user, sent = prepare_reset(
        db_session,
        monkeypatch,
    )

    reset_password(
        db_session,
        user,
        sent[0]["otp"],
        "NewPassword123!",
    )

    with pytest.raises(HTTPException) as exc:
        reset_password(
            db_session,
            user,
            sent[0]["otp"],
            "AnotherPassword123!",
        )

    assert exc.value.status_code == 400

    assert authenticate_user(
        db_session,
        user.email,
        "NewPassword123!",
    ).id == user.id
