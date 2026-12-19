import asyncio
import os
import secrets
from urllib.parse import urlsplit

import pytest
from redis.asyncio import Redis

from backend.app.memory.config import MemorySettings
from backend.app.memory.exceptions import MemoryUnavailableError
from backend.app.memory.otp_config import OTPSettings
from backend.app.memory.otp_engine import OTPEngine
from backend.app.memory.otp_types import OTPPurpose, OTPStatus
from backend.app.memory.store import MemoryStore

EMAIL = OTPPurpose.EMAIL_VERIFICATION
RESET = OTPPurpose.PASSWORD_RESET


def run_real_test(operation):
    url = os.environ.get("TONE_TEST_REDIS_URL")

    if not url:
        pytest.skip("Dedicated Redis test URL is required")

    parsed = urlsplit(url)

    if parsed.hostname not in {"127.0.0.1", "localhost", "::1"}:
        pytest.fail("Integration tests require local test Redis")

    async def runner():
        client = Redis.from_url(
            url,
            decode_responses=True,
            socket_timeout=3,
            socket_connect_timeout=3,
        )

        prefix = f"tone_integration_{secrets.token_hex(12)}"

        config = MemorySettings(
            memory_key_prefix=prefix,
        )

        store = MemoryStore(client, config)

        engine = OTPEngine(
            client,
            OTPSettings(
                otp_hash_secret=secrets.token_hex(32),
                otp_length=6,
                memory_otp_ttl=180,
                memory_resend_ttl=60,
                otp_max_attempts=5,
            ),
        )

        engine.prefix = prefix

        try:
            assert await client.ping()

            await operation(client, store, engine)

        finally:
            try:
                async for key in client.scan_iter(match=f"{prefix}:*"):
                    await client.delete(key)
            finally:
                await client.aclose()

    asyncio.run(runner())


def test_real_redis_connection():
    async def operation(client, store, engine):
        assert await client.ping()

    run_real_test(operation)


def test_real_memory_storage():
    async def operation(client, store, engine):
        value = {
            "event": "communication",
            "sequence": 1,
        }

        assert await store.write(
            "context",
            "user1",
            "session1",
            value,
            180,
        )

        assert (
            await store.read(
                "context",
                "user1",
                "session1",
            )
            == value
        )

    run_real_test(operation)


def test_real_memory_expiration():
    async def operation(client, store, engine):
        await store.write(
            "context",
            "user1",
            "session1",
            {"sequence": 1},
            1,
        )

        await asyncio.sleep(1.2)

        assert (
            await store.read(
                "context",
                "user1",
                "session1",
            )
            is None
        )

    run_real_test(operation)


def test_real_atomic_consumption():
    async def operation(client, store, engine):
        await store.write(
            "token",
            "user1",
            "token1",
            {"valid": True},
            180,
        )

        results = await asyncio.gather(
            *[
                store.consume(
                    "token",
                    "user1",
                    "token1",
                )
                for _ in range(30)
            ]
        )

        assert sum(result is not None for result in results) == 1

    run_real_test(operation)


def test_real_otp_issuance():
    async def operation(client, store, engine):
        issued = await engine.issue(
            "user1",
            EMAIL,
        )

        assert issued.status == OTPStatus.ISSUED
        assert issued.otp is not None
        assert len(issued.otp) == 6

        key, cooldown = engine.keys(
            "user1",
            EMAIL,
        )

        data = await client.hgetall(key)

        assert len(data["digest"]) == 64
        assert issued.otp not in data.values()

        assert 0 < await client.ttl(key) <= 180
        assert 0 < await client.ttl(cooldown) <= 60

    run_real_test(operation)


def test_real_otp_verification():
    async def operation(client, store, engine):
        issued = await engine.issue(
            "user1",
            EMAIL,
        )

        result = await engine.verify(
            "user1",
            EMAIL,
            issued.otp,
        )

        assert result.verified

    run_real_test(operation)


def test_real_otp_replay():
    async def operation(client, store, engine):
        issued = await engine.issue(
            "user1",
            EMAIL,
        )

        first = await engine.verify(
            "user1",
            EMAIL,
            issued.otp,
        )

        second = await engine.verify(
            "user1",
            EMAIL,
            issued.otp,
        )

        assert first.verified
        assert second.status == OTPStatus.EXPIRED

    run_real_test(operation)


def test_real_concurrent_otp_verification():
    async def operation(client, store, engine):
        issued = await engine.issue(
            "user1",
            EMAIL,
        )

        results = await asyncio.gather(
            *[
                engine.verify(
                    "user1",
                    EMAIL,
                    issued.otp,
                )
                for _ in range(30)
            ]
        )

        assert sum(result.verified for result in results) == 1

    run_real_test(operation)


def test_real_concurrent_otp_issuance():
    async def operation(client, store, engine):
        results = await asyncio.gather(
            *[
                engine.issue(
                    "user1",
                    EMAIL,
                )
                for _ in range(30)
            ]
        )

        assert sum(result.status == OTPStatus.ISSUED for result in results) == 1

        assert sum(result.status == OTPStatus.COOLDOWN for result in results) == 29

    run_real_test(operation)


def test_real_otp_attempt_limit():
    async def operation(client, store, engine):
        issued = await engine.issue(
            "user1",
            EMAIL,
        )

        replacement = "0" if issued.otp[0] != "0" else "1"

        incorrect = replacement + issued.otp[1:]

        for _ in range(5):
            result = await engine.verify(
                "user1",
                EMAIL,
                incorrect,
            )

        assert result.status == OTPStatus.LOCKED

        correct = await engine.verify(
            "user1",
            EMAIL,
            issued.otp,
        )

        assert correct.status == OTPStatus.LOCKED

    run_real_test(operation)


def test_real_purpose_isolation():
    async def operation(client, store, engine):
        issued = await engine.issue(
            "user1",
            EMAIL,
        )

        result = await engine.verify(
            "user1",
            RESET,
            issued.otp,
        )

        assert result.status == OTPStatus.EXPIRED

    run_real_test(operation)


def test_real_user_isolation():
    async def operation(client, store, engine):
        issued = await engine.issue(
            "user1",
            EMAIL,
        )

        result = await engine.verify(
            "user2",
            EMAIL,
            issued.otp,
        )

        assert result.status == OTPStatus.EXPIRED

    run_real_test(operation)


def test_real_context_renewal():
    async def operation(client, store, engine):
        await store.write(
            "meeting",
            "user1",
            "meeting1",
            {"sequence": 1},
            30,
        )

        assert await store.renew(
            "meeting",
            "user1",
            "meeting1",
            300,
        )

        ttl = await store.remaining_ttl(
            "meeting",
            "user1",
            "meeting1",
        )

        assert 290 <= ttl <= 300

    run_real_test(operation)


def test_redis_failure_handling():
    async def runner():
        client = Redis.from_url(
            "redis://127.0.0.1:1/0",
            socket_timeout=0.5,
            socket_connect_timeout=0.5,
            retry_on_timeout=False,
        )

        store = MemoryStore(client)

        try:
            with pytest.raises(MemoryUnavailableError):
                await store.read(
                    "context",
                    "user1",
                    "session1",
                )
        finally:
            await client.aclose()

    asyncio.run(runner())
