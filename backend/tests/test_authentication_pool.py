import anyio
import pytest

from fastapi import HTTPException
from redis.exceptions import ConnectionError

from backend.app.memory.otp_types import OTPPurpose
from backend.app.services.redis_authentication import (
    RedisAuthentication,
    active_redis_client,
)


def test_shared_redis_connection(monkeypatch):
    gateway = RedisAuthentication()
    shared_client = object()

    def unexpected_connection():
        pytest.fail("A new Redis connection was created.")

    monkeypatch.setattr(
        gateway,
        "create_client",
        unexpected_connection,
    )

    async def operation(engine):
        return engine.client

    async def execute():
        token = active_redis_client.set(shared_client)

        try:
            first = await gateway.execute(operation)
            second = await gateway.execute(operation)

            assert first is shared_client
            assert second is shared_client
        finally:
            active_redis_client.reset(token)

    anyio.run(execute)


def test_redis_connection_failure_is_sanitized(monkeypatch):
    gateway = RedisAuthentication()

    def unavailable():
        raise ConnectionError("Internal connection failure")

    monkeypatch.setattr(
        gateway,
        "create_client",
        unavailable,
    )

    with pytest.raises(HTTPException) as exc:
        gateway.run(
            gateway.issue_async,
            "test-owner",
            OTPPurpose.EMAIL_VERIFICATION,
        )

    assert exc.value.status_code == 503
    assert "Internal connection failure" not in exc.value.detail


def test_cleanup_failure_does_not_raise(monkeypatch):
    gateway = RedisAuthentication()

    async def failed_revoke(*args):
        raise ConnectionError("Redis unavailable")

    monkeypatch.setattr(
        gateway,
        "revoke_async",
        failed_revoke,
    )

    result = gateway.safe_revoke(
        "test-owner",
        OTPPurpose.EMAIL_VERIFICATION,
        "test-challenge",
    )

    assert result is False


def test_missing_challenge_does_not_revoke(monkeypatch):
    gateway = RedisAuthentication()

    def unexpected_call(*args):
        pytest.fail("Revocation should not run.")

    monkeypatch.setattr(
        gateway,
        "run",
        unexpected_call,
    )

    assert gateway.safe_revoke(
        "test-owner",
        OTPPurpose.EMAIL_VERIFICATION,
        None,
    ) is False
