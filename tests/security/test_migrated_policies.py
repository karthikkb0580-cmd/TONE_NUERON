import pytest

from backend.app.security.api_guard import APISecurityGuard
from backend.app.security.api_config import get_api_security_policies
from backend.app.security.config import get_security_policies


@pytest.mark.parametrize(
    "path,method,required",
    [
        (
            "/api/v1/auth/register",
            "POST",
            {"registration", "ip_authentication"},
        ),
        (
            "/api/v1/auth/login",
            "POST",
            {"login", "authentication", "ip_authentication"},
        ),
        (
            "/api/v1/account/change-password",
            "POST",
            {"password_change"},
        ),
        (
            "/api/v1/account",
            "DELETE",
            {"account_deletion"},
        ),
        (
            "/api/v1/privacy/export",
            "GET",
            {"privacy_export"},
        ),
        (
            "/api/v1/communication/analyze",
            "POST",
            {"ml_inference", "global_ml"},
        ),
        (
            "/api/v1/ai/grammar",
            "POST",
            {"ml_inference", "global_ml"},
        ),
        (
            "/api/v1/ai/toxicity",
            "POST",
            {"ml_inference", "global_ml"},
        ),
    ],
)
def test_migrated_endpoint_policy(path, method, required):
    guard = APISecurityGuard(
        limiter=None,
        policies=get_api_security_policies(),
    )

    selected = set(
        guard.resolve_policies(path, method)
    )

    assert required.issubset(selected)
    assert {"global_api", "ip_api"}.issubset(selected)


def test_all_api_policies_defined():
    api = get_api_security_policies()
    security = get_security_policies()

    names = set(api.default_policies)

    for endpoint in api.endpoints:
        names.update(endpoint.policies)

    assert names.issubset(security.policies)


def test_privacy_export_method_isolation():
    guard = APISecurityGuard(
        limiter=None,
        policies=get_api_security_policies(),
    )

    assert "privacy_export" not in guard.resolve_policies(
        "/api/v1/privacy/export",
        "POST",
    )


@pytest.mark.parametrize(
    "path",
    [
        "/api/v1/communication/analyze",
        "/api/v1/ai/tone",
        "/api/v1/ai/grammar",
        "/api/v1/ai/toxicity",
        "/api/v1/ai/rewrite",
    ],
)
def test_production_account_ml_policy(path):
    from backend.app.security.account_guard import AccountSecurityGuard

    guard = AccountSecurityGuard(limiter=None)

    policies = guard.resolve_policies(path, "POST")

    assert "user_api" in policies
    assert "user_ml" in policies


def test_account_ml_method_isolation():
    from backend.app.security.account_guard import AccountSecurityGuard

    guard = AccountSecurityGuard(limiter=None)

    assert "user_ml" not in guard.resolve_policies(
        "/api/v1/communication/analyze",
        "GET",
    )


def test_ml_quota_configuration():
    policies = get_security_policies().policies

    for name in ("ml_inference", "user_ml"):
        policy = policies[name]

        assert policy.capacity == 100
        assert policy.cost == 5
        assert policy.refill_rate == pytest.approx(5 / 61 if name == "ml_inference" else 2)
