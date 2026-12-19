import asyncio
import os
import secrets
from urllib.parse import urlsplit

import pytest
from redis.asyncio import Redis

from backend.app.security.config import (
    BucketPolicy,
    SecurityPolicies,
    SecuritySettings,
)
from backend.app.security.exceptions import (
    SecurityUnavailableError,
)
from backend.app.security.multi_bucket import (
    BucketRequirement,
    MultiBucketLimiter,
)
from backend.app.security.token_bucket import TokenBucket


def run_real_test(operation):
    url = os.environ.get("TONE_TEST_REDIS_URL")

    if not url:
        pytest.skip("Dedicated test Redis not configured")

    if urlsplit(url).hostname not in {
        "127.0.0.1",
        "localhost",
        "::1",
    }:
        pytest.fail("Integration tests require local Redis")

    async def runner():
        clients = [
            Redis.from_url(
                url,
                decode_responses=True,
                socket_timeout=3,
                socket_connect_timeout=3,
            )
            for _ in range(3)
        ]

        prefix = f"tone_shield_test_{secrets.token_hex(12)}"

        settings = SecuritySettings(
            security_key_prefix=prefix,
            security_bucket_min_ttl=60,
        )

        policies = SecurityPolicies(
            version=1,
            policies={
                "general": BucketPolicy(
                    capacity=20,
                    refill_rate=0.001,
                    cost=1,
                ),
                "weighted": BucketPolicy(
                    capacity=100,
                    refill_rate=0.001,
                    cost=20,
                ),
                "fast": BucketPolicy(
                    capacity=2,
                    refill_rate=10,
                    cost=1,
                ),
            },
        )

        buckets = [TokenBucket(client, settings, policies) for client in clients]

        connected = False

        try:
            await clients[0].ping()
            connected = True
            await operation(clients, buckets)

        finally:
            try:
                if connected:
                    async for key in clients[0].scan_iter(match=f"{prefix}:*"):
                        await clients[0].delete(key)
            finally:
                for client in clients:
                    await client.aclose()

    asyncio.run(runner())


def test_real_bucket_connection():
    async def operation(clients, buckets):
        assert await clients[0].ping()

    run_real_test(operation)


def test_real_bucket_consumption():
    async def operation(clients, buckets):
        result = await buckets[0].consume("user", "user1", "general")

        assert result.allowed
        assert result.remaining == 19

    run_real_test(operation)


def test_real_distributed_state():
    async def operation(clients, buckets):
        await buckets[0].consume("user", "user1", "general", cost=20)

        result = await buckets[1].consume("user", "user1", "general")

        assert not result.allowed

    run_real_test(operation)


def test_real_distributed_concurrency():
    async def operation(clients, buckets):
        results = await asyncio.gather(
            *[
                buckets[index % 3].consume("user", "user1", "general")
                for index in range(100)
            ]
        )

        assert sum(result.allowed for result in results) == 20

    run_real_test(operation)


def test_real_weighted_concurrency():
    async def operation(clients, buckets):
        results = await asyncio.gather(
            *[
                buckets[index % 3].consume("user", "user1", "weighted")
                for index in range(50)
            ]
        )

        assert sum(result.allowed for result in results) == 5

    run_real_test(operation)


def test_real_user_isolation():
    async def operation(clients, buckets):
        await buckets[0].consume("user", "user1", "general", cost=20)

        result = await buckets[1].consume("user", "user2", "general")

        assert result.allowed
        assert result.remaining == 19

    run_real_test(operation)


def test_real_scope_isolation():
    async def operation(clients, buckets):
        await buckets[0].consume("user", "identity1", "general", cost=20)

        result = await buckets[1].consume("ip", "identity1", "general")

        assert result.allowed

    run_real_test(operation)


def test_real_policy_isolation():
    async def operation(clients, buckets):
        await buckets[0].consume("user", "user1", "general", cost=20)

        result = await buckets[1].consume("user", "user1", "weighted")

        assert result.allowed
        assert result.remaining == 80

    run_real_test(operation)


def test_real_refill():
    async def operation(clients, buckets):
        await buckets[0].consume("user", "user1", "fast", cost=2)

        await asyncio.sleep(0.35)

        result = await buckets[1].consume("user", "user1", "fast")

        assert result.allowed
        assert 0 <= result.remaining <= 1

    run_real_test(operation)


def test_real_retry_after():
    async def operation(clients, buckets):
        await buckets[0].consume("user", "user1", "general", cost=20)

        result = await buckets[1].consume("user", "user1", "general")

        assert not result.allowed
        assert 0 < result.retry_after <= 1000

    run_real_test(operation)


def test_real_bucket_ttl():
    async def operation(clients, buckets):
        await buckets[0].consume("user", "user1", "general")

        key = buckets[0].build_key("user", "user1", "general")

        ttl = await clients[0].ttl(key)

        assert 0 < ttl <= 20000

    run_real_test(operation)


def test_real_bucket_expiration():
    async def operation(clients, buckets):
        await buckets[0].consume("user", "user1", "general", cost=20)

        key = buckets[0].build_key("user", "user1", "general")

        await clients[0].expire(key, 1)

        await asyncio.sleep(1.2)

        result = await buckets[1].consume("user", "user1", "general")

        assert result.allowed
        assert result.remaining == 19

    run_real_test(operation)


def test_real_constant_size_state():
    async def operation(clients, buckets):
        for index in range(100):
            await buckets[index % 3].consume("user", "user1", "general")

        key = buckets[0].build_key("user", "user1", "general")

        state = await clients[0].hgetall(key)

        assert set(state) == {
            "tokens",
            "updated_at",
        }

        assert len(state) == 2

    run_real_test(operation)


def test_real_redis_unavailable():
    async def operation():
        client = Redis.from_url(
            "redis://127.0.0.1:1/0",
            socket_timeout=0.5,
            socket_connect_timeout=0.5,
        )

        bucket = TokenBucket(client)

        try:
            with pytest.raises(SecurityUnavailableError):
                await bucket.consume("user", "user1", "general_api")
        finally:
            await client.aclose()

    asyncio.run(operation())


def test_real_multi_bucket_concurrency():
    async def operation(clients, buckets):
        limiters = [MultiBucketLimiter(bucket) for bucket in buckets]

        results = await asyncio.gather(
            *[
                limiters[index % 3].consume(
                    [
                        BucketRequirement(
                            "user",
                            f"user{index}",
                            "general",
                        ),
                        BucketRequirement(
                            "global",
                            "service",
                            "general",
                        ),
                    ]
                )
                for index in range(100)
            ]
        )

        assert sum(result.allowed for result in results) == 20

    run_real_test(operation)


def test_real_multi_bucket_no_partial_deduction():
    async def operation(clients, buckets):
        await buckets[0].consume(
            "global",
            "service",
            "general",
            cost=20,
        )

        limiter = MultiBucketLimiter(buckets[1])

        result = await limiter.consume(
            [
                BucketRequirement(
                    "user",
                    "user1",
                    "general",
                ),
                BucketRequirement(
                    "global",
                    "service",
                    "general",
                ),
            ]
        )

        key = buckets[2].build_key(
            "user",
            "user1",
            "general",
        )

        assert not result.allowed
        assert not await clients[2].exists(key)

    run_real_test(operation)


def test_real_single_and_multi_bucket_share_state():
    async def operation(clients, buckets):
        await buckets[0].consume(
            "user",
            "user1",
            "general",
            cost=20,
        )

        limiter = MultiBucketLimiter(buckets[1])

        result = await limiter.consume(
            [
                BucketRequirement(
                    "user",
                    "user1",
                    "general",
                ),
                BucketRequirement(
                    "global",
                    "service",
                    "general",
                ),
            ]
        )

        assert not result.allowed

    run_real_test(operation)
