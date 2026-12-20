from unittest.mock import Mock

import httpx
import pytest

from backend.app.core.exceptions import EmailDeliveryError
from backend.app.services import email_service
from backend.app.services.email_config import EmailDeliverySettings


def configure(monkeypatch):
    monkeypatch.setattr(
        email_service,
        "get_email_delivery_settings",
        lambda: EmailDeliverySettings(
            email_delivery_max_attempts=3,
            email_delivery_retry_delay=0,
        ),
    )


def accepted_response():
    return httpx.Response(
        201,
        json={"messageId": "test-message"},
        request=httpx.Request(
            "POST",
            "https://api.brevo.com/v3/smtp/email",
        ),
    )


def test_connection_retry(monkeypatch):
    configure(monkeypatch)

    post = Mock(
        side_effect=[
            httpx.ConnectError("Unavailable"),
            accepted_response(),
        ]
    )

    monkeypatch.setattr(
        email_service.httpx,
        "post",
        post,
    )

    email_service.send_email(
        "test@example.com",
        "Test",
        "Body",
    )

    assert post.call_count == 2


def test_retry_limit(monkeypatch):
    configure(monkeypatch)

    post = Mock(
        side_effect=httpx.ConnectError("Unavailable")
    )

    monkeypatch.setattr(
        email_service.httpx,
        "post",
        post,
    )

    with pytest.raises(EmailDeliveryError):
        email_service.send_email(
            "test@example.com",
            "Test",
            "Body",
        )

    assert post.call_count == 3


def test_read_timeout_not_retried(monkeypatch):
    configure(monkeypatch)

    post = Mock(
        side_effect=httpx.ReadTimeout("Unknown outcome")
    )

    monkeypatch.setattr(
        email_service.httpx,
        "post",
        post,
    )

    with pytest.raises(EmailDeliveryError):
        email_service.send_email(
            "test@example.com",
            "Test",
            "Body",
        )

    assert post.call_count == 1


@pytest.mark.parametrize(
    "status",
    [400, 401, 403, 429, 500, 503],
)
def test_provider_rejection_not_retried(
    monkeypatch,
    status,
):
    configure(monkeypatch)

    post = Mock(
        return_value=httpx.Response(
            status,
            request=httpx.Request(
                "POST",
                "https://api.brevo.com/v3/smtp/email",
            ),
        )
    )

    monkeypatch.setattr(
        email_service.httpx,
        "post",
        post,
    )

    with pytest.raises(EmailDeliveryError):
        email_service.send_email(
            "test@example.com",
            "Test",
            "Body",
        )

    assert post.call_count == 1