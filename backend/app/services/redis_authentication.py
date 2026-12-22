import logging
from collections.abc import Callable
from contextlib import asynccontextmanager
from contextvars import ContextVar

import anyio
from anyio import from_thread
from fastapi import HTTPException
from redis.asyncio import Redis
from redis.exceptions import RedisError

from backend.app.core.config import settings
from backend.app.memory.config import get_memory_settings
from backend.app.memory.exceptions import MemoryUnavailableError
from backend.app.memory.otp_engine import OTPEngine
from backend.app.memory.otp_types import OTPPurpose, OTPStatus


logger = logging.getLogger(__name__)

active_redis_client = ContextVar(
    "authentication_redis_client",
    default=None,
)


class RedisAuthentication:
    def create_client(self):
        config = get_memory_settings()

        return Redis.from_url(
            settings.REDIS_URL,
            decode_responses=True,
            max_connections=config.memory_max_connections,
            socket_timeout=config.memory_socket_timeout,
            socket_connect_timeout=config.memory_connect_timeout,
        )

    async def close_client(self, client):
        try:
            await client.aclose()
        except RedisError:
            logger.warning(
                "Authentication Redis connection cleanup failed."
            )

    @asynccontextmanager
    async def connection_scope(self):
        client = self.create_client()

        try:
            yield client
        finally:
            await self.close_client(client)

    def run(self, operation, *args):
        try:
            from_thread.check_cancelled()
        except RuntimeError:
            return anyio.run(operation, *args)

        return from_thread.run(operation, *args)

    async def execute(self, operation, *args):
        try:
            client = active_redis_client.get()

            if client is not None:
                return await operation(
                    OTPEngine(client),
                    *args,
                )

            async with self.connection_scope() as client:
                return await operation(
                    OTPEngine(client),
                    *args,
                )

        except (MemoryUnavailableError, RedisError) as exc:
            raise HTTPException(
                status_code=503,
                detail="Authentication service temporarily unavailable.",
            ) from exc

    async def issue_async(self, owner_id, purpose):
        return await self.execute(
            OTPEngine.issue,
            owner_id,
            purpose,
        )

    async def verify_async(self, owner_id, purpose, otp):
        return await self.execute(
            OTPEngine.verify,
            owner_id,
            purpose,
            otp,
        )

    async def revoke_async(
        self,
        owner_id,
        purpose,
        challenge_id,
    ):
        return await self.execute(
            OTPEngine.revoke_challenge,
            owner_id,
            purpose,
            challenge_id,
        )

    def safe_revoke(
        self,
        owner_id,
        purpose,
        challenge_id,
    ):
        if not challenge_id:
            return False

        try:
            return self.run(
                self.revoke_async,
                owner_id,
                purpose,
                challenge_id,
            )
        except Exception:
            logger.warning(
                "Authentication challenge cleanup failed."
            )

            return False

    def issue(
        self,
        owner_id: str,
        purpose: OTPPurpose,
        recipient: str,
        sender: Callable,
    ):
        result = self.run(
            self.issue_async,
            owner_id,
            purpose,
        )

        if result.status in {
            OTPStatus.COOLDOWN,
            OTPStatus.LOCKED,
        }:
            raise HTTPException(
                status_code=429,
                detail="Please wait before requesting another code.",
                headers={
                    "Retry-After": str(
                        max(1, result.retry_after)
                    )
                },
            )

        if (
            result.status != OTPStatus.ISSUED
            or not result.otp
            or not result.challenge_id
        ):
            raise HTTPException(
                status_code=503,
                detail="Unable to issue verification code.",
            )

        try:
            sender(
                recipient_email=recipient,
                otp=result.otp,
            )

        except Exception:
            self.safe_revoke(
                owner_id,
                purpose,
                result.challenge_id,
            )

            raise

        return result.challenge_id

    def verify(
        self,
        owner_id: str,
        purpose: OTPPurpose,
        otp: str,
    ):
        result = self.run(
            self.verify_async,
            owner_id,
            purpose,
            otp,
        )

        if result.status == OTPStatus.VERIFIED:
            return

        if result.status == OTPStatus.LOCKED:
            headers = {}

            if result.retry_after > 0:
                headers["Retry-After"] = str(
                    result.retry_after
                )

            raise HTTPException(
                status_code=429,
                detail="Too many incorrect OTP attempts.",
                headers=headers,
            )

        raise HTTPException(
            status_code=400,
            detail="Invalid or expired OTP.",
        )


redis_authentication = RedisAuthentication()
