import pytest


@pytest.mark.parametrize(
    "path",
    [
        "/api/v1/auth/signup/verify",
        "/api/v1/auth/signup/complete",
        "/api/v1/auth/refresh",
    ],
)
def test_authentication_operation_isolation(client, path):
    for _ in range(5):
        response = client.post(path, json={})
        assert response.status_code == 422, response.text

    response = client.post(path, json={})

    assert response.status_code == 429
    assert int(response.headers["Retry-After"]) > 0

    response = client.post(
        "/api/v1/auth/login",
        json={},
    )

    assert response.status_code == 422, response.text


def test_authentication_shared_ip_limit(client):
    paths = [
        "/api/v1/auth/signup/verify",
        "/api/v1/auth/signup/complete",
        "/api/v1/auth/refresh",
        "/api/v1/auth/login",
    ]

    for _ in range(5):
        for path in paths:
            response = client.post(path, json={})
            assert response.status_code == 422, response.text

    response = client.post(
        "/api/v1/auth/signup/start",
        json={},
    )

    assert response.status_code == 429
    assert int(response.headers["Retry-After"]) > 0


def test_authentication_policy_resolution():
    from backend.app.security.api_guard import APISecurityGuard
    from backend.app.security.api_config import get_api_security_policies

    guard = APISecurityGuard(
        limiter=None,
        policies=get_api_security_policies(),
    )

    expected = {
        "/api/v1/auth/signup/start": "registration",
        "/api/v1/auth/signup/resend": "registration",
        "/api/v1/auth/signup/verify": "signup_verification",
        "/api/v1/auth/signup/complete": "signup_completion",
        "/api/v1/auth/login": "login",
        "/api/v1/auth/refresh": "session_refresh",
    }

    for path, policy in expected.items():
        resolved = set(
            guard.resolve_policies(path, "POST")
        )

        assert resolved == {
            "global_api",
            "ip_api",
            "ip_authentication",
            policy,
        }
