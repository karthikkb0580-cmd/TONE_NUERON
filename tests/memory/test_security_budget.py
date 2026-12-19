import asyncio

import pytest
from fakeredis.aioredis import FakeRedis

from backend.app.memory.exceptions import (
    MemoryValidationError,
)
from backend.app.memory.otp_types import OTPPurpose
from backend.app.memory.security_budget import (
    BudgetType,
    OTPSecurityBudget,
)
from backend.app.memory.security_config import (
    OTPSecuritySettings,
)

EMAIL = OTPPurpose.EMAIL_VERIFICATION
RESET = OTPPurpose.PASSWORD_RESET

VERIFY = BudgetType.VERIFICATION
ISSUE = BudgetType.ISSUANCE


def run_test(operation):
    async def runner():
        client = FakeRedis(
            decode_responses=True,
        )

        config = OTPSecuritySettings(
            otp_max_cumulative_attempts=10,
            otp_attempt_window_seconds=900,
            otp_max_issuances=5,
            otp_issuance_window_seconds=900,
        )

        budget = OTPSecurityBudget(
            client,
            config,
            prefix="tone_security_test",
        )

        try:
            await operation(client, budget)
        finally:
            await client.aclose()

    asyncio.run(runner())


def test_initial_budget():
    async def operation(client, budget):
        result = await budget.inspect("user1", EMAIL, VERIFY)

        assert result.allowed
        assert result.remaining == 10

    run_test(operation)


def test_consume_verification_budget():
    async def operation(client, budget):
        result = await budget.consume("user1", EMAIL, VERIFY)

        assert result.allowed
        assert result.remaining == 9

    run_test(operation)


def test_cumulative_attempt_limit():
    async def operation(client, budget):
        for _ in range(10):
            result = await budget.consume("user1", EMAIL, VERIFY)

            assert result.allowed

        blocked = await budget.consume("user1", EMAIL, VERIFY)

        assert not blocked.allowed
        assert blocked.remaining == 0
        assert blocked.retry_after > 0

    run_test(operation)


def test_issuance_limit():
    async def operation(client, budget):
        for _ in range(5):
            result = await budget.consume("user1", EMAIL, ISSUE)

            assert result.allowed

        blocked = await budget.consume("user1", EMAIL, ISSUE)

        assert not blocked.allowed

    run_test(operation)


def test_user_isolation():
    async def operation(client, budget):
        await budget.consume("user1", EMAIL, VERIFY)

        result = await budget.inspect("user2", EMAIL, VERIFY)

        assert result.remaining == 10

    run_test(operation)


def test_purpose_isolation():
    async def operation(client, budget):
        await budget.consume("user1", EMAIL, VERIFY)

        result = await budget.inspect("user1", RESET, VERIFY)

        assert result.remaining == 10

    run_test(operation)


def test_budget_type_isolation():
    async def operation(client, budget):
        await budget.consume("user1", EMAIL, VERIFY)

        result = await budget.inspect("user1", EMAIL, ISSUE)

        assert result.remaining == 5

    run_test(operation)


def test_budget_expiration():
    async def operation(client, budget):
        await budget.consume("user1", EMAIL, VERIFY)

        key = budget.key("user1", EMAIL, VERIFY)

        await client.expire(key, 1)

        await asyncio.sleep(1.2)

        result = await budget.inspect("user1", EMAIL, VERIFY)

        assert result.remaining == 10

    run_test(operation)


def test_concurrent_verification_budget():
    async def operation(client, budget):
        results = await asyncio.gather(
            *[budget.consume("user1", EMAIL, VERIFY) for _ in range(50)]
        )

        assert sum(result.allowed for result in results) == 10

    run_test(operation)


def test_concurrent_issuance_budget():
    async def operation(client, budget):
        results = await asyncio.gather(
            *[budget.consume("user1", EMAIL, ISSUE) for _ in range(50)]
        )

        assert sum(result.allowed for result in results) == 5

    run_test(operation)


def test_budget_ttl():
    async def operation(client, budget):
        await budget.consume("user1", EMAIL, VERIFY)

        key = budget.key("user1", EMAIL, VERIFY)

        ttl = await client.ttl(key)

        assert 0 < ttl <= 900

    run_test(operation)


def test_inspection_does_not_consume():
    async def operation(client, budget):
        for _ in range(20):
            result = await budget.inspect("user1", EMAIL, VERIFY)

            assert result.remaining == 10

    run_test(operation)


def test_invalid_owner():
    async def operation(client, budget):
        with pytest.raises(MemoryValidationError):
            await budget.consume("invalid:owner", EMAIL, VERIFY)

    run_test(operation)


def test_budget_window_not_extended():
    async def operation(client, budget):
        await budget.consume("user1", EMAIL, VERIFY)

        key = budget.key("user1", EMAIL, VERIFY)

        await client.expire(key, 30)

        await budget.consume("user1", EMAIL, VERIFY)

        assert 0 < await client.ttl(key) <= 30

    run_test(operation)
