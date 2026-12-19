import asyncio
import os
import secrets
from urllib.parse import urlsplit

import pytest
from redis.asyncio import Redis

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

        prefix = f"tone_budget_test_{secrets.token_hex(12)}"

        config = OTPSecuritySettings(
            otp_max_cumulative_attempts=10,
            otp_attempt_window_seconds=900,
            otp_max_issuances=5,
            otp_issuance_window_seconds=900,
        )

        budgets = [
            OTPSecurityBudget(
                client,
                config,
                prefix=prefix,
            )
            for client in clients
        ]

        connected = False

        try:
            await clients[0].ping()
            connected = True
            await operation(clients, budgets)

        finally:
            try:
                if connected:
                    async for key in clients[0].scan_iter(match=f"{prefix}:*"):
                        await clients[0].delete(key)
            finally:
                for client in clients:
                    await client.aclose()

    asyncio.run(runner())


def test_real_cumulative_verification():
    async def operation(clients, budgets):
        results = await asyncio.gather(
            *[
                budgets[index % 3].consume("user1", EMAIL, VERIFY)
                for index in range(100)
            ]
        )

        assert sum(result.allowed for result in results) == 10

    run_real_test(operation)


def test_real_cumulative_issuance():
    async def operation(clients, budgets):
        results = await asyncio.gather(
            *[budgets[index % 3].consume("user1", EMAIL, ISSUE) for index in range(100)]
        )

        assert sum(result.allowed for result in results) == 5

    run_real_test(operation)


def test_real_shared_budget():
    async def operation(clients, budgets):
        await budgets[0].consume("user1", EMAIL, VERIFY)

        result = await budgets[1].inspect("user1", EMAIL, VERIFY)

        assert result.remaining == 9

    run_real_test(operation)


def test_real_budget_user_isolation():
    async def operation(clients, budgets):
        await budgets[0].consume("user1", EMAIL, VERIFY)

        result = await budgets[1].inspect("user2", EMAIL, VERIFY)

        assert result.remaining == 10

    run_real_test(operation)


def test_real_budget_purpose_isolation():
    async def operation(clients, budgets):
        await budgets[0].consume("user1", EMAIL, VERIFY)

        result = await budgets[1].inspect("user1", RESET, VERIFY)

        assert result.remaining == 10

    run_real_test(operation)


def test_real_budget_expiration():
    async def operation(clients, budgets):
        await budgets[0].consume("user1", EMAIL, VERIFY)

        key = budgets[0].key("user1", EMAIL, VERIFY)

        await clients[0].expire(key, 1)

        await asyncio.sleep(1.2)

        result = await budgets[1].inspect("user1", EMAIL, VERIFY)

        assert result.remaining == 10

    run_real_test(operation)


def test_real_budget_window_not_extended():
    async def operation(clients, budgets):
        await budgets[0].consume("user1", EMAIL, VERIFY)

        key = budgets[0].key("user1", EMAIL, VERIFY)

        await clients[0].expire(key, 30)

        await budgets[1].consume("user1", EMAIL, VERIFY)

        assert 0 < await clients[0].ttl(key) <= 30

    run_real_test(operation)


def test_real_blocked_budget():
    async def operation(clients, budgets):
        for _ in range(10):
            await budgets[0].consume("user1", EMAIL, VERIFY)

        result = await budgets[2].consume("user1", EMAIL, VERIFY)

        assert not result.allowed
        assert result.remaining == 0
        assert 0 < result.retry_after <= 900

    run_real_test(operation)
