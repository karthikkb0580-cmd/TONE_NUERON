from types import SimpleNamespace
from unittest.mock import AsyncMock
from uuid import uuid4

import pytest

from fastapi import FastAPI, HTTPException, Request
from fastapi.testclient import TestClient

from backend.app.security.account_guard import (
    AccountSecurityGuard,
    enforce_account_security,
)

from backend.app.security.account_config import (
    AccountSecuritySettings,
    AccountEndpointPolicy,
)

from backend.app.security.exceptions import (
    SecurityUnavailableError,
)


@pytest.fixture
def guard():
    return AccountSecurityGuard(
        AsyncMock(),
        AccountSecuritySettings(
            account_default_policies=["user_api"],
            account_endpoint_policies=[
                AccountEndpointPolicy(
                    path="/api/v1/analysis",
                    methods=["POST"],
                    policies=["user_ml"],
                )
            ],
        ),
    )


def test_default_account_policy(guard):
    assert guard.resolve_policies(
        "/api/v1/profile",
        "GET",
    ) == ["user_api"]


def test_weighted_account_policy(guard):
    assert guard.resolve_policies(
        "/api/v1/analysis",
        "POST",
    ) == ["user_api", "user_ml"]


def test_method_isolation(guard):
    assert guard.resolve_policies(
        "/api/v1/analysis",
        "GET",
    ) == ["user_api"]


def test_endpoint_boundary(guard):
    assert guard.resolve_policies(
        "/api/v1/analysisfake",
        "POST",
    ) == ["user_api"]


def test_user_scope(guard):
    user_id = uuid4()

    requirements = guard.requirements(
        user_id,
        "/api/v1/analysis",
        "POST",
    )

    assert all(
        item.scope == "user"
        for item in requirements
    )

    assert all(
        item.identity == str(user_id)
        for item in requirements
    )


def test_account_isolation(guard):
    first = guard.requirements(
        uuid4(),
        "/api/v1/profile",
        "GET",
    )

    second = guard.requirements(
        uuid4(),
        "/api/v1/profile",
        "GET",
    )

    assert first[0].identity != second[0].identity


def test_invalid_account_identity(guard):
    with pytest.raises(ValueError):
        guard.requirements(
            "invalid-user",
            "/api/v1/profile",
            "GET",
        )


def test_duplicate_policy_removed():
    guard = AccountSecurityGuard(
        AsyncMock(),
        AccountSecuritySettings(
            account_default_policies=[
                "user_api",
                "user_api",
            ],
            account_endpoint_policies=[],
        ),
    )

    assert guard.resolve_policies(
        "/api/v1/profile",
        "GET",
    ) == ["user_api"]


def create_app(decision=None, error=None):
    app = FastAPI()

    guard = AsyncMock()

    guard.enforce.return_value = decision

    if error:
        guard.enforce.side_effect = error

    app.state.tone_shield_account_guard = guard

    user_id = uuid4()

    @app.get("/api/v1/profile")
    async def profile(request: Request):
        await enforce_account_security(
            request,
            user_id,
        )

        return {"status": "allowed"}

    return app, guard


def test_allowed_account():
    app, guard = create_app(
        SimpleNamespace(
            allowed=True,
            retry_after=0,
        )
    )

    with TestClient(app) as client:
        response = client.get("/api/v1/profile")

    assert response.status_code == 200

    guard.enforce.assert_awaited_once()


def test_exhausted_account():
    app, guard = create_app(
        SimpleNamespace(
            allowed=False,
            retry_after=15,
        )
    )

    with TestClient(app) as client:
        response = client.get("/api/v1/profile")

    assert response.status_code == 429
    assert response.headers["Retry-After"] == "15"


def test_account_redis_failure():
    app, guard = create_app(
        error=SecurityUnavailableError(
            "Redis unavailable"
        )
    )

    with TestClient(app) as client:
        response = client.get("/api/v1/profile")

    assert response.status_code == 503


def test_missing_account_guard():
    app, guard = create_app()

    del app.state.tone_shield_account_guard

    with TestClient(app) as client:
        response = client.get("/api/v1/profile")

    assert response.status_code == 503

def test_duplicate_account_enforcement():
    app = FastAPI()

    guard = AsyncMock()

    guard.enforce.return_value = SimpleNamespace(
        allowed=True,
        retry_after=0,
    )

    app.state.tone_shield_account_guard = guard

    user_id = uuid4()

    @app.get("/api/v1/profile")
    async def profile(request: Request):
        await enforce_account_security(
            request,
            user_id,
        )

        await enforce_account_security(
            request,
            user_id,
        )

        return {"status": "allowed"}

    with TestClient(app) as client:
        response = client.get("/api/v1/profile")

    assert response.status_code == 200

    guard.enforce.assert_awaited_once()


def test_conflicting_account_identity():
    app = FastAPI()

    guard = AsyncMock()

    guard.enforce.return_value = SimpleNamespace(
        allowed=True,
        retry_after=0,
    )

    app.state.tone_shield_account_guard = guard

    first_user = uuid4()
    second_user = uuid4()

    @app.get("/api/v1/profile")
    async def profile(request: Request):
        await enforce_account_security(
            request,
            first_user,
        )

        await enforce_account_security(
            request,
            second_user,
        )

        return {"status": "allowed"}

    with TestClient(app) as client:
        response = client.get("/api/v1/profile")

    assert response.status_code == 403

    guard.enforce.assert_awaited_once()