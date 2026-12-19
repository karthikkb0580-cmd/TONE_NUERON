import asyncio

import pytest
from fakeredis.aioredis import FakeRedis
from redis.exceptions import ConnectionError

from backend.app.security.config import (
    BucketPolicy,
    SecurityPolicies,
    SecuritySettings,
)
from backend.app.security.exceptions import (
    SecurityUnavailableError,
    SecurityValidationError,
)
from backend.app.security.multi_bucket import (
    BucketRequirement,
    MultiBucketLimiter,
)
from backend.app.security.token_bucket import TokenBucket


def run_test(operation):
    async def runner():
        client = FakeRedis(
            decode_responses=True,
        )

        settings = SecuritySettings(
            security_key_prefix="tone_multi_test",
            security_bucket_min_ttl=60,
            security_max_buckets_per_request=8,
        )

        policies = SecurityPolicies(
            version=1,
            policies={
                "user": BucketPolicy(
                    capacity=10,
                    refill_rate=0.001,
                    cost=1,
                ),
                "ip": BucketPolicy(
                    capacity=20,
                    refill_rate=0.001,
                    cost=1,
                ),
                "global": BucketPolicy(
                    capacity=5,
                    refill_rate=0.001,
                    cost=1,
                ),
                "weighted": BucketPolicy(
                    capacity=100,
                    refill_rate=0.001,
                    cost=20,
                ),
            },
        )

        bucket = TokenBucket(
            client,
            settings,
            policies,
        )

        limiter = MultiBucketLimiter(bucket)

        try:
            await operation(
                client,
                bucket,
                limiter,
            )
        finally:
            await client.aclose()

    asyncio.run(runner())


def requirements(user="user1"):
    return [
        BucketRequirement("user", user, "user"),
        BucketRequirement("ip", "127.0.0.1", "ip"),
        BucketRequirement("global", "service", "global"),
    ]


def test_all_buckets_allow():
    async def operation(client, bucket, limiter):
        result = await limiter.consume(requirements())

        assert result.allowed
        assert len(result.decisions) == 3
        assert result.retry_after == 0

    run_test(operation)


def test_all_buckets_deduct():
    async def operation(client, bucket, limiter):
        result = await limiter.consume(requirements())

        balances = [decision.remaining for decision in result.decisions]

        assert balances == [9, 19, 4]

    run_test(operation)


def test_global_bucket_blocks():
    async def operation(client, bucket, limiter):
        await bucket.consume(
            "global",
            "service",
            "global",
            cost=5,
        )

        result = await limiter.consume(requirements())

        assert not result.allowed
        assert result.retry_after > 0

    run_test(operation)


def test_no_partial_deduction():
    async def operation(client, bucket, limiter):
        await bucket.consume(
            "global",
            "service",
            "global",
            cost=5,
        )

        user_key = bucket.build_key("user", "user1", "user")

        ip_key = bucket.build_key("ip", "127.0.0.1", "ip")

        result = await limiter.consume(requirements())

        assert not result.allowed
        assert not await client.exists(user_key)
        assert not await client.exists(ip_key)

    run_test(operation)


def test_existing_balance_not_modified():
    async def operation(client, bucket, limiter):
        await bucket.consume(
            "user",
            "user1",
            "user",
            cost=3,
        )

        await bucket.consume(
            "global",
            "service",
            "global",
            cost=5,
        )

        key = bucket.build_key("user", "user1", "user")

        before = await client.hgetall(key)

        result = await limiter.consume(requirements())

        after = await client.hgetall(key)

        assert not result.allowed
        assert before == after

    run_test(operation)


def test_global_concurrency():
    async def operation(client, bucket, limiter):
        results = await asyncio.gather(
            *[limiter.consume(requirements(f"user{index}")) for index in range(50)]
        )

        assert sum(result.allowed for result in results) == 5

    run_test(operation)


def test_same_user_concurrency():
    async def operation(client, bucket, limiter):
        results = await asyncio.gather(
            *[limiter.consume(requirements()) for _ in range(50)]
        )

        assert sum(result.allowed for result in results) == 5

    run_test(operation)


def test_weighted_multi_bucket():
    async def operation(client, bucket, limiter):
        result = await limiter.consume(
            [
                BucketRequirement(
                    "user",
                    "user1",
                    "weighted",
                ),
                BucketRequirement(
                    "global",
                    "service",
                    "weighted",
                ),
            ]
        )

        assert result.allowed

        assert all(decision.remaining == 80 for decision in result.decisions)

    run_test(operation)


def test_custom_cost():
    async def operation(client, bucket, limiter):
        result = await limiter.consume(
            [
                BucketRequirement(
                    "user",
                    "user1",
                    "user",
                    cost=4,
                ),
                BucketRequirement(
                    "global",
                    "service",
                    "global",
                    cost=2,
                ),
            ]
        )

        assert result.allowed

        assert [decision.remaining for decision in result.decisions] == [6, 3]

    run_test(operation)


def test_duplicate_bucket_rejected():
    async def operation(client, bucket, limiter):
        requirement = BucketRequirement("user", "user1", "user")

        with pytest.raises(SecurityValidationError):
            await limiter.consume([requirement, requirement])

    run_test(operation)


def test_empty_requirements():
    async def operation(client, bucket, limiter):
        with pytest.raises(SecurityValidationError):
            await limiter.consume([])

    run_test(operation)


def test_maximum_bucket_count():
    async def operation(client, bucket, limiter):
        items = [
            BucketRequirement(
                "user",
                f"user{index}",
                "user",
            )
            for index in range(9)
        ]

        with pytest.raises(SecurityValidationError):
            await limiter.consume(items)

    run_test(operation)


def test_invalid_cost():
    async def operation(client, bucket, limiter):
        for cost in (
            0,
            -1,
            True,
            1000,
            float("nan"),
            float("inf"),
        ):
            with pytest.raises(SecurityValidationError):
                await limiter.consume(
                    [
                        BucketRequirement(
                            "user",
                            "user1",
                            "user",
                            cost=cost,
                        )
                    ]
                )

    run_test(operation)


def test_maximum_retry_after():
    async def operation(client, bucket, limiter):
        await bucket.consume(
            "user",
            "user1",
            "user",
            cost=10,
        )

        await bucket.consume(
            "global",
            "service",
            "global",
            cost=5,
        )

        result = await limiter.consume(requirements())

        assert not result.allowed

        assert result.retry_after == max(
            decision.retry_after for decision in result.decisions
        )

    run_test(operation)


def test_redis_failure(monkeypatch):
    async def operation(client, bucket, limiter):
        async def unavailable(*args, **kwargs):
            raise ConnectionError("Redis unavailable")

        monkeypatch.setattr(
            client,
            "eval",
            unavailable,
        )

        with pytest.raises(SecurityUnavailableError):
            await limiter.consume(requirements())

    run_test(operation)
