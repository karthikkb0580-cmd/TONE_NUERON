import asyncio
import os
import secrets
from unittest.mock import patch
from urllib.parse import urlsplit

import pytest
import fakeredis
from fakeredis.aioredis import FakeRedis
from redis.asyncio import Redis

from backend.app.memory.otp_config import OTPSettings
from backend.app.memory.otp_engine import OTPEngine
from backend.app.memory.otp_types import OTPPurpose, OTPStatus
from backend.app.memory.security_budget import BudgetType
from backend.app.memory.security_config import OTPSecuritySettings


EMAIL = OTPPurpose.EMAIL_VERIFICATION
RESET = OTPPurpose.PASSWORD_RESET


def wrong_otp(otp):
    return ("0" if otp[0] != "0" else "1") + otp[1:]


def run_test(operation, real=False):
    async def runner():
        if real:
            url = os.environ.get("TONE_TEST_REDIS_URL")

            if not url:
                pytest.skip("Dedicated test Redis not configured")

            if urlsplit(url).hostname not in {
                "localhost",
                "127.0.0.1",
                "::1",
            }:
                pytest.fail("Local test Redis required")

            clients = [
                Redis.from_url(
                    url,
                    decode_responses=True,
                    socket_timeout=3,
                    socket_connect_timeout=3,
                )
                for _ in range(2)
            ]
        else:
            server = fakeredis.FakeServer()

            clients = [
                FakeRedis(
                    server=server,
                    decode_responses=True,
                )
                for _ in range(2)
            ]

        prefix = f"tone_atomic_otp_{secrets.token_hex(12)}"

        otp_config = OTPSettings(
            otp_hash_secret=secrets.token_hex(32),
            otp_max_attempts=5,
            memory_resend_ttl=60,
        )

        security_config = OTPSecuritySettings(
            otp_max_cumulative_attempts=3,
            otp_attempt_window_seconds=900,
            otp_max_issuances=3,
            otp_issuance_window_seconds=900,
        )

        engines = [
            OTPEngine(
                client,
                otp_config,
                security_config,
            )
            for client in clients
        ]

        for engine in engines:
            engine.prefix = prefix

        connected = False

        try:
            await clients[0].ping()
            connected = True

            await operation(*engines)

        finally:
            try:
                if connected:
                    async for key in clients[0].scan_iter(
                        match=f"{prefix}:*"
                    ):
                        await clients[0].delete(key)
            finally:
                for client in clients:
                    await client.aclose()

    asyncio.run(runner())


@pytest.mark.parametrize("real", [False, True])
def test_resend_preserves_cumulative_limit(real):
    async def operation(first, second):
        issued = await first.issue("user1", EMAIL)

        for _ in range(2):
            result = await first.verify(
                "user1",
                EMAIL,
                wrong_otp(issued.otp),
            )

            assert result.status == OTPStatus.INVALID

        _, cooldown = first.keys("user1", EMAIL)

        await first.client.delete(cooldown)

        replacement = await second.issue("user1", EMAIL)

        assert replacement.status == OTPStatus.ISSUED

        result = await second.verify(
            "user1",
            EMAIL,
            wrong_otp(replacement.otp),
        )

        assert result.status == OTPStatus.LOCKED
        assert result.retry_after > 0

        correct = await first.verify(
            "user1",
            EMAIL,
            replacement.otp,
        )

        assert correct.status == OTPStatus.LOCKED

        await first.client.delete(cooldown)

        blocked = await first.issue("user1", EMAIL)

        assert blocked.status == OTPStatus.LOCKED

    run_test(operation, real)


@pytest.mark.parametrize("real", [False, True])
def test_cumulative_issuance_limit(real):
    async def operation(first, second):
        _, cooldown = first.keys("user1", EMAIL)

        for index in range(3):
            engine = first if index % 2 == 0 else second

            result = await engine.issue("user1", EMAIL)

            assert result.status == OTPStatus.ISSUED

            await engine.client.delete(cooldown)

        blocked = await first.issue("user1", EMAIL)

        assert blocked.status == OTPStatus.LOCKED
        assert blocked.retry_after > 0
        assert blocked.otp is None

    run_test(operation, real)


@pytest.mark.parametrize("real", [False, True])
def test_cooldown_does_not_consume_issuance_budget(real):
    async def operation(first, second):
        await first.issue("user1", EMAIL)

        results = await asyncio.gather(
            *[
                second.issue("user1", EMAIL)
                for _ in range(20)
            ]
        )

        assert all(
            result.status == OTPStatus.COOLDOWN
            for result in results
        )

        budget = await first.budget.inspect(
            "user1",
            EMAIL,
            BudgetType.ISSUANCE,
        )

        assert budget.remaining == 2

    run_test(operation, real)


@pytest.mark.parametrize("real", [False, True])
def test_distributed_verification_budget(real):
    async def operation(first, second):
        issued = await first.issue("user1", EMAIL)

        results = await asyncio.gather(
            *[
                (first if index % 2 == 0 else second).verify(
                    "user1",
                    EMAIL,
                    wrong_otp(issued.otp),
                )
                for index in range(30)
            ]
        )

        assert not any(result.verified for result in results)

        budget = await first.budget.inspect(
            "user1",
            EMAIL,
            BudgetType.VERIFICATION,
        )

        assert budget.remaining == 0

        key, _ = first.keys("user1", EMAIL)

        assert int(await first.client.hget(key, "attempts")) == 3

    run_test(operation, real)


@pytest.mark.parametrize("real", [False, True])
def test_distributed_replay_prevention(real):
    async def operation(first, second):
        issued = await first.issue("user1", EMAIL)

        results = await asyncio.gather(
            *[
                (first if index % 2 == 0 else second).verify(
                    "user1",
                    EMAIL,
                    issued.otp,
                )
                for index in range(30)
            ]
        )

        assert sum(result.verified for result in results) == 1

        budget = await first.budget.inspect(
            "user1",
            EMAIL,
            BudgetType.VERIFICATION,
        )

        assert budget.remaining == 2

    run_test(operation, real)


@pytest.mark.parametrize("real", [False, True])
def test_revocation_preserves_budget(real):
    async def operation(first, second):
        issued = await first.issue("user1", EMAIL)

        await first.verify(
            "user1",
            EMAIL,
            wrong_otp(issued.otp),
        )

        await first.revoke("user1", EMAIL)

        budget = await second.budget.inspect(
            "user1",
            EMAIL,
            BudgetType.VERIFICATION,
        )

        assert budget.remaining == 2

    run_test(operation, real)


@pytest.mark.parametrize("real", [False, True])
def test_budget_window_not_renewed(real):
    async def operation(first, second):
        issued = await first.issue("user1", EMAIL)

        await first.verify(
            "user1",
            EMAIL,
            wrong_otp(issued.otp),
        )

        key = first.budget.key(
            "user1",
            EMAIL,
            BudgetType.VERIFICATION,
        )

        await first.client.expire(key, 30)

        await second.verify(
            "user1",
            EMAIL,
            wrong_otp(issued.otp),
        )

        assert 0 < await first.client.ttl(key) <= 30

    run_test(operation, real)


@pytest.mark.parametrize("real", [False, True])
def test_replaced_challenge_rejected(real):
    async def operation(first, second):
        issued = await first.issue("user1", EMAIL)

        _, cooldown = first.keys("user1", EMAIL)

        original_eval = first.client.eval

        replacement = None

        async def replace_then_verify(*args, **kwargs):
            nonlocal replacement

            await second.client.delete(cooldown)

            replacement = await second.issue("user1", EMAIL)

            return await original_eval(*args, **kwargs)

        with patch.object(
            first.client,
            "eval",
            side_effect=replace_then_verify,
        ):
            result = await first.verify(
                "user1",
                EMAIL,
                issued.otp,
            )

        assert not result.verified
        assert result.status == OTPStatus.INVALID

        budget = await first.budget.inspect(
            "user1",
            EMAIL,
            BudgetType.VERIFICATION,
        )

        assert budget.remaining == 3

        result = await second.verify(
            "user1",
            EMAIL,
            replacement.otp,
        )

        assert result.verified

    run_test(operation, real)


@pytest.mark.parametrize("real", [False, True])
def test_security_budget_isolation(real):
    async def operation(first, second):
        issued = await first.issue("user1", EMAIL)

        await first.verify(
            "user1",
            EMAIL,
            wrong_otp(issued.otp),
        )

        other_user = await second.budget.inspect(
            "user2",
            EMAIL,
            BudgetType.VERIFICATION,
        )

        other_purpose = await second.budget.inspect(
            "user1",
            RESET,
            BudgetType.VERIFICATION,
        )

        assert other_user.remaining == 3
        assert other_purpose.remaining == 3

    run_test(operation, real)