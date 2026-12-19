import asyncio

import pytest
from fakeredis.aioredis import FakeRedis
from redis.exceptions import ConnectionError

from backend.app.security.config import (
    BucketPolicy,
    SecurityPolicies,
    SecuritySettings,
    get_security_policies,
)
from backend.app.security.exceptions import (
    SecurityPolicyError,
    SecurityUnavailableError,
    SecurityValidationError,
)
from backend.app.security.token_bucket import (
    TokenBucket,
)


def run_test(operation):
    async def runner():
        client = FakeRedis(
            decode_responses=True,
        )

        settings = SecuritySettings(
            security_key_prefix="tone_shield_test",
            security_bucket_min_ttl=60,
        )

        policies = SecurityPolicies(
            version=1,
            policies={
                "general": BucketPolicy(
                    capacity=10,
                    refill_rate=0.001,
                    cost=1,
                ),
                "weighted": BucketPolicy(
                    capacity=10,
                    refill_rate=0.001,
                    cost=3,
                ),
                "fast": BucketPolicy(
                    capacity=2,
                    refill_rate=10,
                    cost=1,
                ),
            },
        )

        bucket = TokenBucket(
            client,
            settings,
            policies,
        )

        try:
            await operation(
                client,
                bucket,
            )
        finally:
            await client.aclose()

    asyncio.run(runner())


def test_first_request_allowed():
    async def operation(client, bucket):
        result = await bucket.consume(
            "user",
            "user1",
            "general",
        )

        assert result.allowed
        assert result.remaining == 9

    run_test(operation)


def test_bucket_exhaustion():
    async def operation(client, bucket):
        for _ in range(10):
            result = await bucket.consume(
                "user",
                "user1",
                "general",
            )

            assert result.allowed

        blocked = await bucket.consume(
            "user",
            "user1",
            "general",
        )

        assert not blocked.allowed
        assert blocked.retry_after > 0

    run_test(operation)


def test_weighted_consumption():
    async def operation(client, bucket):
        result = await bucket.consume(
            "user",
            "user1",
            "weighted",
        )

        assert result.allowed
        assert result.remaining == 7
        assert result.cost == 3

    run_test(operation)


def test_custom_cost():
    async def operation(client, bucket):
        result = await bucket.consume(
            "user",
            "user1",
            "general",
            cost=5,
        )

        assert result.allowed
        assert result.remaining == 5

    run_test(operation)


def test_invalid_cost():
    async def operation(client, bucket):
        for cost in (
            0,
            -1,
            11,
            True,
            float("nan"),
            float("inf"),
        ):
            with pytest.raises(SecurityValidationError):
                await bucket.consume(
                    "user",
                    "user1",
                    "general",
                    cost=cost,
                )

    run_test(operation)


def test_unknown_policy():
    async def operation(client, bucket):
        with pytest.raises(SecurityPolicyError):
            await bucket.consume(
                "user",
                "user1",
                "unknown",
            )

    run_test(operation)


def test_user_isolation():
    async def operation(client, bucket):
        await bucket.consume(
            "user",
            "user1",
            "general",
            cost=10,
        )

        result = await bucket.consume(
            "user",
            "user2",
            "general",
        )

        assert result.allowed
        assert result.remaining == 9

    run_test(operation)


def test_scope_isolation():
    async def operation(client, bucket):
        await bucket.consume(
            "user",
            "identity1",
            "general",
            cost=10,
        )

        result = await bucket.consume(
            "ip",
            "identity1",
            "general",
        )

        assert result.allowed

    run_test(operation)


def test_policy_isolation():
    async def operation(client, bucket):
        await bucket.consume(
            "user",
            "user1",
            "general",
            cost=10,
        )

        result = await bucket.consume(
            "user",
            "user1",
            "weighted",
        )

        assert result.allowed

    run_test(operation)


def test_concurrent_consumption():
    async def operation(client, bucket):
        results = await asyncio.gather(
            *[
                bucket.consume(
                    "user",
                    "user1",
                    "general",
                )
                for _ in range(50)
            ]
        )

        assert sum(result.allowed for result in results) == 10

    run_test(operation)


def test_concurrent_weighted_consumption():
    async def operation(client, bucket):
        results = await asyncio.gather(
            *[
                bucket.consume(
                    "user",
                    "user1",
                    "weighted",
                )
                for _ in range(30)
            ]
        )

        assert sum(result.allowed for result in results) == 3

    run_test(operation)


def test_token_refill():
    async def operation(client, bucket):
        await bucket.consume(
            "user",
            "user1",
            "fast",
            cost=2,
        )

        await asyncio.sleep(0.3)

        result = await bucket.consume(
            "user",
            "user1",
            "fast",
        )

        assert result.allowed

    run_test(operation)


def test_capacity_not_exceeded():
    async def operation(client, bucket):
        await bucket.consume(
            "user",
            "user1",
            "fast",
        )

        await asyncio.sleep(0.3)

        result = await bucket.consume(
            "user",
            "user1",
            "fast",
        )

        assert result.remaining <= 1

    run_test(operation)


def test_bucket_ttl():
    async def operation(client, bucket):
        await bucket.consume(
            "user",
            "user1",
            "general",
        )

        key = bucket.build_key(
            "user",
            "user1",
            "general",
        )

        ttl = await client.ttl(key)

        assert 0 < ttl <= 10000

    run_test(operation)


def test_identity_not_stored_directly():
    async def operation(client, bucket):
        identity = "user@example.org"

        key = bucket.build_key(
            "user",
            identity,
            "general",
        )

        assert identity not in key

    run_test(operation)


def test_invalid_scope():
    async def operation(client, bucket):
        with pytest.raises(SecurityValidationError):
            await bucket.consume(
                "invalid:scope",
                "user1",
                "general",
            )

    run_test(operation)


def test_invalid_identity():
    async def operation(client, bucket):
        with pytest.raises(SecurityValidationError):
            await bucket.consume(
                "user",
                "",
                "general",
            )

    run_test(operation)


def test_retry_after():
    async def operation(client, bucket):
        await bucket.consume(
            "user",
            "user1",
            "general",
            cost=10,
        )

        result = await bucket.consume(
            "user",
            "user1",
            "general",
        )

        assert not result.allowed
        assert 990 <= result.retry_after <= 1000

    run_test(operation)


def test_bucket_expiration():
    async def operation(client, bucket):
        await bucket.consume(
            "user",
            "user1",
            "general",
            cost=10,
        )

        key = bucket.build_key(
            "user",
            "user1",
            "general",
        )

        await client.expire(
            key,
            1,
        )

        await asyncio.sleep(1.2)

        result = await bucket.consume(
            "user",
            "user1",
            "general",
        )

        assert result.allowed
        assert result.remaining == 9

    run_test(operation)


def test_configured_policies():
    policies = get_security_policies()

    assert "general_api" in policies.policies
    assert "authentication" in policies.policies
    assert "multimodal" in policies.policies


def test_redis_failure(monkeypatch):
    async def operation(client, bucket):
        async def unavailable(*args, **kwargs):
            raise ConnectionError("Redis unavailable")

        monkeypatch.setattr(
            client,
            "eval",
            unavailable,
        )

        with pytest.raises(SecurityUnavailableError):
            await bucket.consume(
                "user",
                "user1",
                "general",
            )

    run_test(operation)
