import hashlib

from fastapi import HTTPException
from redis.exceptions import RedisError

from backend.app.memory.exceptions import MemoryUnavailableError
from backend.app.memory.otp_types import OTPPurpose
from backend.app.memory.registration_grant import RegistrationGrantEngine
from backend.app.services.email_service import send_verification_email
from backend.app.services.redis_authentication import (
    active_redis_client,
    redis_authentication,
)


class RegistrationService:
    purpose = OTPPurpose.SIGNUP_VERIFICATION

    @staticmethod
    def normalize_email(email: str) -> str:
        return email.strip().lower()

    def owner_id(self, email: str) -> str:
        normalized = self.normalize_email(email)

        return hashlib.sha256(
            normalized.encode("utf-8")
        ).hexdigest()

    def start(self, email: str) -> None:
        email = self.normalize_email(email)

        redis_authentication.issue(
            owner_id=self.owner_id(email),
            purpose=self.purpose,
            recipient=email,
            sender=send_verification_email,
        )

    async def execute_grant(self, operation: str, *args):
        try:
            client = active_redis_client.get()

            if client is not None:
                engine = RegistrationGrantEngine(client)
                return await getattr(engine, operation)(*args)

            async with redis_authentication.connection_scope() as client:
                engine = RegistrationGrantEngine(client)
                return await getattr(engine, operation)(*args)

        except (MemoryUnavailableError, RedisError) as exc:
            raise HTTPException(
                status_code=503,
                detail="Registration service temporarily unavailable.",
            ) from exc

    def verify(self, email: str, otp: str) -> tuple[str, int]:
        email = self.normalize_email(email)

        redis_authentication.verify(
            owner_id=self.owner_id(email),
            purpose=self.purpose,
            otp=otp,
        )

        return redis_authentication.run(
            self.execute_grant,
            "issue",
            email,
        )

    def consume(self, email: str, token: str) -> None:
        accepted = redis_authentication.run(
            self.execute_grant,
            "consume",
            self.normalize_email(email),
            token,
        )

        if not accepted:
            raise HTTPException(
                status_code=400,
                detail="Registration verification expired or invalid. Please verify your email again.",
            )


registration_service = RegistrationService()
