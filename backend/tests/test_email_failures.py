import httpx
import pytest

from backend.app.core.exceptions import EmailDeliveryError
from backend.app.services import email_service, otp_service
from backend.app.models.user import User
from sqlalchemy import select


def test_email_provider_failure(monkeypatch):

    def fail(*args, **kwargs):
        raise httpx.ConnectError("Provider unavailable")

    monkeypatch.setattr(
        email_service.httpx,
        "post",
        fail,
    )

    with pytest.raises(EmailDeliveryError):
        email_service.send_email(
            "test@example.com",
            "Test",
            "Test body",
        )


def test_email_provider_missing_id(monkeypatch):

    monkeypatch.setattr(
        email_service.httpx,
        "post",
        lambda *args, **kwargs: httpx.Response(
            201, json={}, request=httpx.Request("POST", args[0])
        ),
    )

    with pytest.raises(EmailDeliveryError):
        email_service.send_email(
            "test@example.com",
            "Test",
            "Test body",
        )


def test_brevo_accepts_message_id(monkeypatch):
    def accept(url, *, headers, json, timeout):
        assert url == "https://api.brevo.com/v3/smtp/email"
        assert headers["api-key"] == email_service.settings.BREVO_API_KEY
        assert json["to"] == [{"email": "test@example.com"}]
        assert json["subject"] == "Test"
        return httpx.Response(
            201, json={"messageId": "synthetic-message-id"},
            request=httpx.Request("POST", url),
        )

    monkeypatch.setattr(email_service.httpx, "post", accept)
    assert email_service.send_email("test@example.com", "Test", "Test body") is None


def test_registration_email_failure(
    client,
    db_session,
    monkeypatch,
):

    def fail(*args, **kwargs):
        raise EmailDeliveryError()

    monkeypatch.setattr(
        otp_service,
        "send_verification_email",
        fail,
    )

    response = client.post(
        "/api/v1/auth/register",
        json={
            "email": "emailfailure@example.com",
            "username": "email_failure_test",
            "password": "TestPassword@123",
        },
    )

    assert response.status_code == 503

    user = db_session.scalar(
        select(User).where(
            User.email == "emailfailure@example.com"
        )
    )

    assert user is not None
    assert user.is_verified is False
