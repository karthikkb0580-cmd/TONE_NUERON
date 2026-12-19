import asyncio

import fakeredis.aioredis

from backend.app.memory.otp_config import OTPSettings
from backend.app.memory.otp_engine import OTPEngine
from backend.app.memory.otp_types import (
    OTPPurpose,
    OTPStatus,
)

EMAIL = OTPPurpose.EMAIL_VERIFICATION
RESET = OTPPurpose.PASSWORD_RESET


def run_test(operation, **overrides):
    async def runner():
        client = fakeredis.aioredis.FakeRedis(decode_responses=True)

        values = {
            "otp_hash_secret": "x" * 64,
            "otp_length": 6,
            "memory_otp_ttl": 180,
            "memory_resend_ttl": 60,
            "otp_max_attempts": 5,
        }

        values.update(overrides)

        engine = OTPEngine(
            client,
            OTPSettings(**values),
        )

        try:
            await operation(engine)

        finally:
            await client.aclose()

    asyncio.run(runner())


def wrong_otp(otp):
    replacement = "0" if otp[0] != "0" else "1"
    return replacement + otp[1:]


def test_issue_otp():
    async def operation(engine):
        result = await engine.issue("user1", EMAIL)

        assert result.status == OTPStatus.ISSUED
        assert len(result.otp) == 6
        assert result.expires_in == 180

    run_test(operation)


def test_otp_not_stored_as_plaintext():
    async def operation(engine):
        result = await engine.issue("user1", EMAIL)

        key, _ = engine.keys("user1", EMAIL)

        data = await engine.client.hgetall(key)

        assert result.otp not in data.values()
        assert len(data["digest"]) == 64

    run_test(operation)


def test_correct_otp():
    async def operation(engine):
        issued = await engine.issue("user1", EMAIL)

        result = await engine.verify("user1", EMAIL, issued.otp)

        assert result.verified

    run_test(operation)


def test_wrong_otp():
    async def operation(engine):
        issued = await engine.issue("user1", EMAIL)

        result = await engine.verify("user1", EMAIL, wrong_otp(issued.otp))

        assert result.status == OTPStatus.INVALID
        assert result.remaining_attempts == 4

    run_test(operation)


def test_attempt_limit():
    async def operation(engine):
        issued = await engine.issue("user1", EMAIL)

        for _ in range(5):
            result = await engine.verify("user1", EMAIL, wrong_otp(issued.otp))

        assert result.status == OTPStatus.LOCKED

        result = await engine.verify("user1", EMAIL, issued.otp)

        assert result.status == OTPStatus.LOCKED

    run_test(operation)


def test_otp_replay():
    async def operation(engine):
        issued = await engine.issue("user1", EMAIL)

        first = await engine.verify("user1", EMAIL, issued.otp)

        second = await engine.verify("user1", EMAIL, issued.otp)

        assert first.verified
        assert second.status == OTPStatus.EXPIRED

    run_test(operation)


def test_resend_cooldown():
    async def operation(engine):
        first = await engine.issue("user1", EMAIL)
        second = await engine.issue("user1", EMAIL)

        assert first.status == OTPStatus.ISSUED
        assert second.status == OTPStatus.COOLDOWN
        assert second.otp is None
        assert second.retry_after > 0

    run_test(operation)


def test_user_isolation():
    async def operation(engine):
        issued = await engine.issue("user1", EMAIL)

        result = await engine.verify("user2", EMAIL, issued.otp)

        assert result.status == OTPStatus.EXPIRED

    run_test(operation)


def test_purpose_isolation():
    async def operation(engine):
        issued = await engine.issue("user1", EMAIL)

        result = await engine.verify("user1", RESET, issued.otp)

        assert result.status == OTPStatus.EXPIRED

    run_test(operation)


def test_concurrent_verification():
    async def operation(engine):
        issued = await engine.issue("user1", EMAIL)

        results = await asyncio.gather(
            *[engine.verify("user1", EMAIL, issued.otp) for _ in range(20)]
        )

        assert sum(result.verified for result in results) == 1

    run_test(operation)


def test_concurrent_issuance():
    async def operation(engine):
        results = await asyncio.gather(
            *[engine.issue("user1", EMAIL) for _ in range(20)]
        )

        assert sum(result.status == OTPStatus.ISSUED for result in results) == 1

        assert sum(result.status == OTPStatus.COOLDOWN for result in results) == 19

    run_test(operation)


def test_otp_expiration():
    async def operation(engine):
        issued = await engine.issue("user1", EMAIL)

        key, _ = engine.keys("user1", EMAIL)

        await engine.client.expire(key, 1)

        await asyncio.sleep(1.1)

        result = await engine.verify("user1", EMAIL, issued.otp)

        assert result.status == OTPStatus.EXPIRED

    run_test(operation)


def test_otp_revocation():
    async def operation(engine):
        issued = await engine.issue("user1", EMAIL)

        assert await engine.revoke("user1", EMAIL)

        result = await engine.verify("user1", EMAIL, issued.otp)

        assert result.status == OTPStatus.EXPIRED

    run_test(operation)


def test_configurable_attempt_limit():
    async def operation(engine):
        issued = await engine.issue("user1", EMAIL)

        for _ in range(3):
            result = await engine.verify("user1", EMAIL, wrong_otp(issued.otp))

        assert result.status == OTPStatus.LOCKED

    run_test(operation, otp_max_attempts=3)


def test_resend_after_cooldown():
    async def operation(engine):
        await engine.issue("user1", EMAIL)

        await asyncio.sleep(1.1)

        result = await engine.issue("user1", EMAIL)

        assert result.status == OTPStatus.ISSUED

    run_test(operation, memory_resend_ttl=1)


def test_cooldown_survives_verification():
    async def operation(engine):
        issued = await engine.issue("user1", EMAIL)

        await engine.verify("user1", EMAIL, issued.otp)

        result = await engine.issue("user1", EMAIL)

        assert result.status == OTPStatus.COOLDOWN

    run_test(operation)
