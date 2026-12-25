from unittest.mock import Mock

from backend.app.security.api_guard import APISecurityGuard


def create_guard():
    return APISecurityGuard(Mock())


def test_health_not_protected():
    guard = create_guard()

    assert not guard.is_protected("/health")


def test_readiness_not_protected():
    guard = create_guard()

    assert not guard.is_protected("/ready")


def test_api_protected():
    guard = create_guard()

    assert guard.is_protected("/api/v1/auth/login")


def test_registration_policy():
    guard = create_guard()

    policies = guard.resolve_policies(
        "/api/v1/auth/register",
        "POST",
    )

    assert "registration" in policies
    assert "global_api" in policies
    assert "ip_api" in policies
    assert "ip_authentication" in policies


def test_login_policy():
    guard = create_guard()

    policies = guard.resolve_policies(
        "/api/v1/auth/login",
        "POST",
    )

    assert "authentication" not in policies
    assert "login" in policies
    assert "ip_authentication" in policies


def test_ml_policy():
    guard = create_guard()

    policies = guard.resolve_policies(
        "/api/v1/analysis",
        "POST",
    )

    assert "ml_inference" in policies
    assert "global_ml" in policies


def test_policy_boundary():
    guard = create_guard()

    policies = guard.resolve_policies(
        "/api/v1/analysis_fake",
        "POST",
    )

    assert "ml_inference" not in policies


def test_global_bucket_shared():
    guard = create_guard()

    first = guard.requirements(
        "/api/v1/auth/login",
        "POST",
        "127.0.0.1",
    )

    second = guard.requirements(
        "/api/v1/auth/login",
        "POST",
        "127.0.0.2",
    )

    first_global = next(
        item for item in first
        if item.policy_name == "global_api"
    )

    second_global = next(
        item for item in second
        if item.policy_name == "global_api"
    )

    assert first_global.identity == second_global.identity


def test_ip_bucket_isolation():
    guard = create_guard()

    assert guard.normalize_identity(
        "127.0.0.1"
    ) != guard.normalize_identity(
        "127.0.0.2"
    )


def test_ipv6_normalization():
    guard = create_guard()

    assert guard.normalize_identity(
        "::1"
    ) == guard.normalize_identity(
        "0:0:0:0:0:0:0:1"
    )


def test_no_duplicate_buckets():
    guard = create_guard()

    requirements = guard.requirements(
        "/api/v1/auth/register",
        "POST",
        "127.0.0.1",
    )

    identities = {
        (
            item.scope,
            item.identity,
            item.policy_name,
        )
        for item in requirements
    }

    assert len(identities) == len(requirements)
