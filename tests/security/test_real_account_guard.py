import asyncio
import os

from uuid import uuid4
from urllib.parse import urlsplit

import pytest

from redis.asyncio import Redis

from backend.app.security.account_config import (
    AccountSecuritySettings,
    AccountEndpointPolicy,
)

from backend.app.security.account_guard import (
    AccountSecurityGuard,
)

from backend.app.security.config import (
    BucketPolicy,
    SecurityPolicies,
    SecuritySettings,
)

from backend.app.security.token_bucket import (
    TokenBucket,
)

from backend.app.security.multi_bucket import (
    MultiBucketLimiter,
)


@pytest.fixture
def anyio_backend():
    return "asyncio"


@pytest.fixture
async def guards():
    url = os.environ.get("TONE_TEST_REDIS_URL")

    if not url:
        pytest.skip("Dedicated Redis required")

    if urlsplit(url).hostname not in {
        "localhost",
        "127.0.0.1",
        "::1",
    }:
        pytest.fail("Local test Redis required")

    first_client = Redis.from_url(
        url,
        decode_responses=True,
    )

    second_client = Redis.from_url(
        url,
        decode_responses=True,
    )

    prefix = f"tone_account_test:{uuid4().hex}"

    settings = SecuritySettings(
        security_key_prefix=prefix,
    )

    policies = SecurityPolicies(
        version=1,
        policies={
            "user_api": BucketPolicy(
                capacity=10,
                refill_rate=0.0001,
                cost=1,
            ),
            "user_ml": BucketPolicy(
                capacity=10,
                refill_rate=0.0001,
                cost=5,
            ),
        },
    )

    config = AccountSecuritySettings(
        account_default_policies=["user_api"],
        account_endpoint_policies=[
            AccountEndpointPolicy(
                path="/api/v1/analysis",
                methods=["POST"],
                policies=["user_ml"],
            )
        ],
    )

    first = AccountSecurityGuard(
        MultiBucketLimiter(
            TokenBucket(
                first_client,
                settings=settings,
                policies=policies,
            )
        ),
        config,
    )

    second = AccountSecurityGuard(
        MultiBucketLimiter(
            TokenBucket(
                second_client,
                settings=settings,
                policies=policies,
            )
        ),
        config,
    )

    try:
        await first_client.ping()
        await second_client.ping()

        yield first, second

    finally:
        try:
            keys = [
                key
                async for key in first_client.scan_iter(
                    match=f"{prefix}:*"
                )
            ]

            if keys:
                await first_client.delete(*keys)

        finally:
            await first_client.aclose()
            await second_client.aclose()


@pytest.mark.anyio
async def test_distributed_account_quota(guards):
    first, second = guards

    user = uuid4()

    results = await asyncio.gather(
        *[
            (first if index % 2 else second).enforce(
                user,
                "/api/v1/profile",
                "GET",
            )
            for index in range(100)
        ]
    )

    assert sum(
        result.allowed for result in results
    ) == 10


@pytest.mark.anyio
async def test_distributed_weighted_quota(guards):
    first, second = guards

    user = uuid4()

    results = await asyncio.gather(
        *[
            (first if index % 2 else second).enforce(
                user,
                "/api/v1/analysis",
                "POST",
            )
            for index in range(100)
        ]
    )

    assert sum(
        result.allowed for result in results
    ) == 2


@pytest.mark.anyio
async def test_account_isolation(guards):
    first, second = guards

    user_a = uuid4()
    user_b = uuid4()

    results_a = await asyncio.gather(
        *[
            first.enforce(
                user_a,
                "/api/v1/profile",
                "GET",
            )
            for _ in range(30)
        ]
    )

    results_b = await asyncio.gather(
        *[
            second.enforce(
                user_b,
                "/api/v1/profile",
                "GET",
            )
            for _ in range(30)
        ]
    )

    assert sum(
        result.allowed for result in results_a
    ) == 10

    assert sum(
        result.allowed for result in results_b
    ) == 10


@pytest.mark.anyio
async def test_no_partial_account_deduction(guards):
    first, second = guards

    user = uuid4()

    for _ in range(2):
        result = await first.enforce(
            user,
            "/api/v1/analysis",
            "POST",
        )

        assert result.allowed

    denied = await second.enforce(
        user,
        "/api/v1/analysis",
        "POST",
    )

    assert not denied.allowed

    results = await asyncio.gather(
        *[
            second.enforce(
                user,
                "/api/v1/profile",
                "GET",
            )
            for _ in range(20)
        ]
    )

    assert sum(
        result.allowed for result in results
    ) == 8


@pytest.mark.anyio
async def test_account_retry_after(guards):
    first, second = guards

    user = uuid4()

    for _ in range(10):
        result = await first.enforce(
            user,
            "/api/v1/profile",
            "GET",
        )

        assert result.allowed

    result = await second.enforce(
        user,
        "/api/v1/profile",
        "GET",
    )

    assert not result.allowed
    assert result.retry_after > 0


@pytest.mark.anyio
async def test_shared_account_state(guards):
    first, second = guards

    user = uuid4()

    for _ in range(6):
        result = await first.enforce(
            user,
            "/api/v1/profile",
            "GET",
        )

        assert result.allowed

    results = await asyncio.gather(
        *[
            second.enforce(
                user,
                "/api/v1/profile",
                "GET",
            )
            for _ in range(20)
        ]
    )

    assert sum(
        result.allowed for result in results
    ) == 4