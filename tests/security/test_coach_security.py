import pytest

from backend.app.security.api_guard import APISecurityGuard
from backend.app.security.account_guard import AccountSecurityGuard


@pytest.mark.parametrize(
    "path",
    [
        "/coach",
        "/coach/onboarding",
        "/coach/feedback",
        "/coach/next-lesson",
        "/coach/complete",
        "/coach/weekly-summary",
    ],
)
def test_coach_endpoint_protected(path):
    guard = APISecurityGuard(limiter=None)

    assert guard.is_protected(path)


@pytest.mark.parametrize(
    "path",
    [
        "/coach/onboarding",
        "/coach/feedback",
        "/coach/complete",
    ],
)
def test_coach_api_policies(path):
    guard = APISecurityGuard(limiter=None)

    policies = guard.resolve_policies(path, "POST")

    assert {"global_api", "ip_api", "coach"} <= set(policies)


def test_coach_account_policy():
    guard = AccountSecurityGuard(limiter=None)

    policies = guard.resolve_policies(
        "/coach/feedback",
        "POST",
    )

    assert {"user_api", "user_coach"} <= set(policies)


def test_coach_prefix_boundary():
    guard = APISecurityGuard(limiter=None)

    assert not guard.is_protected("/coaching")
    assert not guard.is_protected("/coach-example")


@pytest.mark.parametrize(
    "path",
    [
        "/",
        "/health",
        "/ready",
        "/docs",
        "/redoc",
        "/openapi.json",
    ],
)
def test_public_endpoints_remain_excluded(path):
    guard = APISecurityGuard(limiter=None)

    assert not guard.is_protected(path)
