from unittest.mock import AsyncMock, Mock

from fastapi import FastAPI
from fastapi.testclient import TestClient

from backend.app.security.api_middleware import (
    ToneShieldMiddleware,
)
from backend.app.security.api_config import (
    APISecuritySettings,
)
from backend.app.security.exceptions import (
    SecurityUnavailableError,
)
from backend.app.security.multi_bucket import (
    MultiBucketResult,
)


def create_client(allowed=True, unavailable=False):
    app = FastAPI()

    guard = Mock()

    guard.is_protected.side_effect = (
        lambda path: path.startswith("/api/")
    )

    guard.enforce = AsyncMock(
        return_value=MultiBucketResult(
            allowed=allowed,
            retry_after=20 if not allowed else 0,
            decisions=(),
        )
    )

    if unavailable:
        guard.enforce.side_effect = (
            SecurityUnavailableError()
        )

    app.add_middleware(
        ToneShieldMiddleware,
        guard=guard,
        config=APISecuritySettings(
            api_security_enabled=True,
        ),
    )

    @app.get("/api/test")
    def protected():
        return {"status": "ok"}

    @app.get("/health")
    def health():
        return {"status": "healthy"}

    return TestClient(app), guard


def test_allowed_request():
    client, guard = create_client()

    response = client.get("/api/test")

    assert response.status_code == 200

    guard.enforce.assert_awaited_once()


def test_blocked_request():
    client, guard = create_client(
        allowed=False,
    )

    response = client.get("/api/test")

    assert response.status_code == 429

    assert response.headers["Retry-After"] == "20"

    assert response.json()["code"] == (
        "RATE_LIMIT_EXCEEDED"
    )


def test_security_failure_closed():
    client, guard = create_client(
        unavailable=True,
    )

    response = client.get("/api/test")

    assert response.status_code == 503

    assert response.json()["code"] == (
        "SECURITY_UNAVAILABLE"
    )


def test_health_available_during_redis_failure():
    client, guard = create_client(
        unavailable=True,
    )

    response = client.get("/health")

    assert response.status_code == 200

    guard.enforce.assert_not_awaited()


def test_forwarded_header_not_trusted():
    client, guard = create_client()

    response = client.get(
        "/api/test",
        headers={
            "X-Forwarded-For": "192.0.2.100",
        },
    )

    assert response.status_code == 200

    assert guard.enforce.call_args.kwargs[
        "address"
    ] != "192.0.2.100"

def test_trusted_proxy_identity_integration(monkeypatch):
    from types import SimpleNamespace
    from backend.app.security import api_middleware

    monkeypatch.setattr(
        api_middleware,
        "get_identity_security_settings",
        lambda: SimpleNamespace(
            security_trusted_proxies=["10.10.0.0/24"]
        ),
    )

    client, guard = create_client()

    with TestClient(
        client.app,
        client=("10.10.0.1", 50000),
    ) as proxy_client:
        response = proxy_client.get(
            "/api/test",
            headers={
                "X-Forwarded-For": "192.0.2.10",
            },
        )

    assert response.status_code == 200

    assert guard.enforce.call_args.kwargs[
        "address"
    ] == "192.0.2.10"


def test_untrusted_proxy_identity_integration(monkeypatch):
    from types import SimpleNamespace
    from backend.app.security import api_middleware

    monkeypatch.setattr(
        api_middleware,
        "get_identity_security_settings",
        lambda: SimpleNamespace(
            security_trusted_proxies=[]
        ),
    )

    client, guard = create_client()

    with TestClient(
        client.app,
        client=("192.0.2.10", 50000),
    ) as direct_client:
        response = direct_client.get(
            "/api/test",
            headers={
                "X-Forwarded-For": "198.51.100.99",
            },
        )

    assert response.status_code == 200

    assert guard.enforce.call_args.kwargs[
        "address"
    ] == "192.0.2.10"


def test_duplicate_forwarded_headers_rejected(monkeypatch):
    from types import SimpleNamespace
    from backend.app.security import api_middleware

    monkeypatch.setattr(
        api_middleware,
        "get_identity_security_settings",
        lambda: SimpleNamespace(
            security_trusted_proxies=["10.10.0.0/24"]
        ),
    )

    client, guard = create_client()

    with TestClient(
        client.app,
        client=("10.10.0.1", 50000),
    ) as proxy_client:
        response = proxy_client.get(
            "/api/test",
            headers=[
                ("X-Forwarded-For", "192.0.2.10"),
                ("X-Forwarded-For", "198.51.100.99"),
            ],
        )

    assert response.status_code == 200

    assert guard.enforce.call_args.kwargs[
        "address"
    ] == "10.10.0.1"
