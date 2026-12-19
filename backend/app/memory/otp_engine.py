import re
import secrets
from dataclasses import dataclass, field

from redis.asyncio import Redis
from redis.exceptions import RedisError

from backend.app.memory.config import get_memory_settings
from backend.app.memory.exceptions import (
    MemoryUnavailableError,
    MemoryValidationError,
)
from backend.app.memory.otp_config import (
    OTPSettings,
    get_otp_settings,
)
from backend.app.memory.otp_crypto import OTPCrypto
from backend.app.memory.otp_scripts import (
    ISSUE_OTP_SCRIPT,
    VERIFY_OTP_SCRIPT,
)
from backend.app.memory.otp_types import (
    OTPPurpose,
    OTPStatus,
    OTPVerificationResult,
)


@dataclass(frozen=True)
class OTPIssueResult:
    status: OTPStatus
    otp: str | None = field(default=None, repr=False)
    expires_in: int = 0
    retry_after: int = 0


class OTPEngine:
    def __init__(
        self,
        client: Redis,
        config: OTPSettings | None = None,
    ):
        self.client = client
        self.config = config or get_otp_settings()
        self.crypto = OTPCrypto(self.config)
        self.prefix = get_memory_settings().memory_key_prefix

    def keys(
        self,
        owner_id: str,
        purpose: OTPPurpose,
    ) -> tuple[str, str]:

        if not re.fullmatch(
            r"[a-zA-Z0-9_.-]{1,128}",
            owner_id,
        ):
            raise MemoryValidationError("Invalid OTP owner identifier.")

        purpose = OTPPurpose(purpose)

        scope = f"{owner_id}:{purpose.value}"
        base = f"{self.prefix}:otp:{{{scope}}}"

        return (
            f"{base}:challenge",
            f"{base}:cooldown",
        )

    async def issue(
        self,
        owner_id: str,
        purpose: OTPPurpose,
    ) -> OTPIssueResult:

        purpose = OTPPurpose(purpose)

        challenge_key, cooldown_key = self.keys(
            owner_id,
            purpose,
        )

        challenge_id = secrets.token_hex(16)
        otp = self.crypto.generate()

        digest = self.crypto.digest(
            owner_id,
            purpose.value,
            challenge_id,
            otp,
        )

        try:
            result = await self.client.eval(
                ISSUE_OTP_SCRIPT,
                2,
                challenge_key,
                cooldown_key,
                challenge_id,
                digest,
                self.config.memory_otp_ttl,
                self.config.memory_resend_ttl,
                self.config.otp_max_attempts,
            )

        except RedisError as exc:
            raise MemoryUnavailableError("OTP issuance is unavailable.") from exc

        status, duration = map(int, result)

        if status == 0:
            return OTPIssueResult(
                status=OTPStatus.COOLDOWN,
                retry_after=max(0, duration),
            )

        return OTPIssueResult(
            status=OTPStatus.ISSUED,
            otp=otp,
            expires_in=duration,
        )

    async def verify(
        self,
        owner_id: str,
        purpose: OTPPurpose,
        otp: str,
    ) -> OTPVerificationResult:

        purpose = OTPPurpose(purpose)

        challenge_key, _ = self.keys(
            owner_id,
            purpose,
        )

        try:
            challenge_id = await self.client.hget(
                challenge_key,
                "challenge_id",
            )

            if challenge_id is None:
                return OTPVerificationResult(
                    status=OTPStatus.EXPIRED,
                )

            if isinstance(challenge_id, bytes):
                challenge_id = challenge_id.decode("utf-8")

            digest = self.crypto.digest(
                owner_id,
                purpose.value,
                challenge_id,
                otp,
            )

            result = await self.client.eval(
                VERIFY_OTP_SCRIPT,
                1,
                challenge_key,
                challenge_id,
                digest,
            )

        except RedisError as exc:
            raise MemoryUnavailableError("OTP verification is unavailable.") from exc

        code, remaining = map(int, result)

        statuses = {
            0: OTPStatus.EXPIRED,
            1: OTPStatus.VERIFIED,
            2: OTPStatus.INVALID,
            3: OTPStatus.LOCKED,
            4: OTPStatus.INVALID,
        }

        return OTPVerificationResult(
            status=statuses[code],
            remaining_attempts=max(0, remaining),
        )

    async def revoke(
        self,
        owner_id: str,
        purpose: OTPPurpose,
    ) -> bool:

        challenge_key, _ = self.keys(
            owner_id,
            purpose,
        )

        try:
            return bool(await self.client.delete(challenge_key))

        except RedisError as exc:
            raise MemoryUnavailableError("OTP revocation is unavailable.") from exc
