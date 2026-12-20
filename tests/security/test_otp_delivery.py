import asyncio
import secrets
from unittest.mock import Mock

import fakeredis.aioredis
import pytest

from backend.app.core.exceptions import EmailDeliveryError
from backend.app.memory.otp_config import OTPSettings
from backend.app.memory.otp_delivery import OTPDeliveryService
from backend.app.memory.otp_engine import OTPEngine
from backend.app.memory.otp_types import OTPPurpose, OTPStatus
from backend.app.memory.security_budget import BudgetType
from backend.app.memory.security_config import OTPSecuritySettings


EMAIL = OTPPurpose.EMAIL_VERIFICATION


def run_test(operation):
    async def runner():
        client = fakeredis.aioredis.FakeRedis(
            decode_responses=True,
        )

        engine = OTPEngine(
            client,
            OTPSettings(
                otp_hash_secret=secrets.token_hex(32),
                memory_resend_ttl=60,
            ),
            OTPSecuritySettings(
                otp_max_issuances=5,
                otp_max_cumulative_attempts=10,
            ),
        )

        engine.prefix = secrets.token_hex(16)

        try:
            await operation(engine)

        finally:
            await client.aclose()

    asyncio.run(runner())


def test_successful_delivery():
    async def operation(engine):
        sender = Mock()

        service = OTPDeliveryService(
            engine,
            sender,
            Mock(),
        )

        result = await service.issue_and_deliver(
            "user1",
            "test@example.com",
            EMAIL,
        )

        assert result.status == OTPStatus.ISSUED
        assert result.otp is None
        assert result.challenge_id is None

        sender.assert_called_once()

        otp = sender.call_args.args[1]

        verified = await engine.verify(
            "user1",
            EMAIL,
            otp,
        )

        assert verified.verified

    run_test(operation)


def test_failed_delivery_revokes_otp():
    async def operation(engine):
        sender = Mock(
            side_effect=EmailDeliveryError()
        )

        service = OTPDeliveryService(
            engine,
            sender,
            Mock(),
        )

        with pytest.raises(EmailDeliveryError):
            await service.issue_and_deliver(
                "user1",
                "test@example.com",
                EMAIL,
            )

        otp = sender.call_args.args[1]

        result = await engine.verify(
            "user1",
            EMAIL,
            otp,
        )

        assert result.status == OTPStatus.EXPIRED

    run_test(operation)


def test_failure_preserves_issuance_budget():
    async def operation(engine):
        service = OTPDeliveryService(
            engine,
            Mock(side_effect=EmailDeliveryError()),
            Mock(),
        )

        with pytest.raises(EmailDeliveryError):
            await service.issue_and_deliver(
                "user1",
                "test@example.com",
                EMAIL,
            )

        budget = await engine.budget.inspect(
            "user1",
            EMAIL,
            BudgetType.ISSUANCE,
        )

        assert budget.remaining == 4

    run_test(operation)


def test_old_failure_cannot_delete_new_otp():
    async def operation(engine):
        first = await engine.issue(
            "user1",
            EMAIL,
        )

        _, cooldown = engine.keys(
            "user1",
            EMAIL,
        )

        await engine.client.delete(cooldown)

        second = await engine.issue(
            "user1",
            EMAIL,
        )

        revoked = await engine.revoke_challenge(
            "user1",
            EMAIL,
            first.challenge_id,
        )

        assert revoked is False

        result = await engine.verify(
            "user1",
            EMAIL,
            second.otp,
        )

        assert result.verified

    run_test(operation)


def test_failed_delivery_allows_recovery():
    async def operation(engine):
        service = OTPDeliveryService(
            engine,
            Mock(side_effect=EmailDeliveryError()),
            Mock(),
        )

        with pytest.raises(EmailDeliveryError):
            await service.issue_and_deliver(
                "user1",
                "test@example.com",
                EMAIL,
            )

        result = await engine.issue(
            "user1",
            EMAIL,
        )

        assert result.status == OTPStatus.ISSUED

    run_test(operation)


def test_cooldown_prevents_duplicate_delivery():
    async def operation(engine):
        sender = Mock()

        service = OTPDeliveryService(
            engine,
            sender,
            Mock(),
        )

        results = await asyncio.gather(
            *[
                service.issue_and_deliver(
                    "user1",
                    "test@example.com",
                    EMAIL,
                )
                for _ in range(20)
            ]
        )

        assert sum(
            result.status == OTPStatus.ISSUED
            for result in results
        ) == 1

        sender.assert_called_once()

    run_test(operation)


def test_repeated_failures_exhaust_budget():
    async def operation(engine):
        sender = Mock(
            side_effect=EmailDeliveryError()
        )

        service = OTPDeliveryService(
            engine,
            sender,
            Mock(),
        )

        for _ in range(5):
            with pytest.raises(EmailDeliveryError):
                await service.issue_and_deliver(
                    "user1",
                    "test@example.com",
                    EMAIL,
                )

        result = await service.issue_and_deliver(
            "user1",
            "test@example.com",
            EMAIL,
        )

        assert result.status == OTPStatus.LOCKED
        assert sender.call_count == 5

    run_test(operation)