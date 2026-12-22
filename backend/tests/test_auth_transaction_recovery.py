import pytest

from sqlalchemy.exc import SQLAlchemyError

from backend.app.memory.otp_types import OTPPurpose
from backend.app.services import otp_service
from backend.app.services import password_reset_service

from backend.tests.test_live_redis_otp import (
    redis_connection,
    challenge_key,
)

from backend.tests.test_otp import (
    create_test_user,
    capture_email,
)


def failed_commit():
    raise SQLAlchemyError("Simulated transaction failure")


def test_email_otp_commit_failure(
    db_session,
    monkeypatch,
    redis_connection,
):
    user = create_test_user(db_session)

    db_session.commit()

    key = challenge_key(
        user,
        OTPPurpose.EMAIL_VERIFICATION,
    )

    sent = capture_email(monkeypatch)

    with monkeypatch.context() as patch:
        patch.setattr(
            db_session,
            "commit",
            failed_commit,
        )

        with pytest.raises(SQLAlchemyError):
            otp_service.create_email_otp(
                db_session,
                user,
            )

    assert len(sent) == 1
    assert not redis_connection.exists(key)

    otp_service.create_email_otp(
        db_session,
        user,
    )

    assert len(sent) == 2
    assert redis_connection.exists(key)


def test_password_reset_commit_failure(
    db_session,
    monkeypatch,
    redis_connection,
):
    user = create_test_user(db_session)

    user.is_verified = True

    db_session.commit()

    key = challenge_key(
        user,
        OTPPurpose.PASSWORD_RESET,
    )

    sent = []

    def fake_delivery(recipient_email, otp):
        sent.append(otp)

    monkeypatch.setattr(
        password_reset_service,
        "send_password_reset_email",
        fake_delivery,
    )

    with monkeypatch.context() as patch:
        patch.setattr(
            db_session,
            "commit",
            failed_commit,
        )

        with pytest.raises(SQLAlchemyError):
            password_reset_service.create_password_reset_otp(
                db_session,
                user,
            )

    assert len(sent) == 1
    assert not redis_connection.exists(key)

    password_reset_service.create_password_reset_otp(
        db_session,
        user,
    )

    assert len(sent) == 2
    assert redis_connection.exists(key)
