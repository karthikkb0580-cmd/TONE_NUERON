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
    REVOKE_CHALLENGE_SCRIPT,
)
from backend.app.memory.otp_types import (
    OTPPurpose,
    OTPStatus,
    OTPVerificationResult,
)
from backend.app.memory.security_budget import (
    BudgetType,
    OTPSecurityBudget,
)
from backend.app.memory.security_config import (
    OTPSecuritySettings,
    get_otp_security_settings,
)


@dataclass(frozen=True)
class OTPIssueResult:
    status: OTPStatus
    otp: str | None = field(default=None, repr=False)
    expires_in: int = 0
    retry_after: int = 0
    challenge_id: str | None = field(default=None, repr=False)


class OTPEngine:
    def __init__(
        self,
        client: Redis,
        config: OTPSettings | None = None,
        security_config: OTPSecuritySettings | None = None,
    ):
        self.client = client
        self.config = config or get_otp_settings()
        self.security_config = (
            security_config or get_otp_security_settings()
        )
        self.crypto = OTPCrypto(self.config)
        self.prefix = get_memory_settings().memory_key_prefix

    @property
    def budget(self) -> OTPSecurityBudget:
        return OTPSecurityBudget(
            self.client,
            self.security_config,
            prefix=self.prefix,
        )

    def keys(
        self,
        owner_id: str,
        purpose: OTPPurpose,
    ) -> tuple[str, str]:

        if not re.fullmatch(
            r"[a-zA-Z0-9_.-]{1,128}",
            owner_id,
        ):
            raise MemoryValidationError(
                "Invalid OTP owner identifier."
            )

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

        issuance_key = self.budget.key(
            owner_id,
            purpose,
            BudgetType.ISSUANCE,
        )

        verification_key = self.budget.key(
            owner_id,
            purpose,
            BudgetType.VERIFICATION,
        )

        issuance_limit, issuance_window = self.budget.policy(
            BudgetType.ISSUANCE
        )

        verification_limit, _ = self.budget.policy(
            BudgetType.VERIFICATION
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
                4,
                challenge_key,
                cooldown_key,
                issuance_key,
                verification_key,
                challenge_id,
                digest,
                self.config.memory_otp_ttl,
                self.config.memory_resend_ttl,
                self.config.otp_max_attempts,
                issuance_limit,
                issuance_window,
                verification_limit,
            )

        except RedisError as exc:
            raise MemoryUnavailableError(
                "OTP issuance is unavailable."
            ) from exc

        status, duration = map(int, result)

        if status == 0:
            return OTPIssueResult(
                status=OTPStatus.COOLDOWN,
                retry_after=max(0, duration),
            )

        if status == 2:
            return OTPIssueResult(
                status=OTPStatus.LOCKED,
                retry_after=max(0, duration),
            )

        if status != 1:
            raise MemoryUnavailableError(
                "Unexpected OTP issuance state."
            )

        return OTPIssueResult(
            status=OTPStatus.ISSUED,
            otp=otp,
            expires_in=duration,
            challenge_id=challenge_id,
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

        verification_key = self.budget.key(
            owner_id,
            purpose,
            BudgetType.VERIFICATION,
        )

        limit, window = self.budget.policy(
            BudgetType.VERIFICATION
        )

        try:
            challenge_id, expected_digest = (
                await self.client.hmget(
                    challenge_key,
                    ["challenge_id", "digest"],
                )
            )

            if challenge_id is None and expected_digest is None:
                return OTPVerificationResult(
                    status=OTPStatus.EXPIRED,
                )

            if challenge_id is None or expected_digest is None:
                raise MemoryUnavailableError(
                    "Invalid OTP challenge state."
                )

            if isinstance(challenge_id, bytes):
                challenge_id = challenge_id.decode("ascii")

            if isinstance(expected_digest, bytes):
                expected_digest = expected_digest.decode("ascii")

            if not re.fullmatch(
                r"[0-9a-f]{32}",
                challenge_id,
            ):
                raise MemoryUnavailableError(
                    "Invalid OTP challenge identifier."
                )

            if not re.fullmatch(
                r"[0-9a-f]{64}",
                expected_digest,
            ):
                raise MemoryUnavailableError(
                    "Invalid OTP digest state."
                )

            matches = self.crypto.verify(
                owner_id,
                purpose.value,
                challenge_id,
                otp,
                expected_digest,
            )

            result = await self.client.eval(
                VERIFY_OTP_SCRIPT,
                2,
                challenge_key,
                verification_key,
                challenge_id,
                int(matches),
                limit,
                window,
            )

        except (RedisError, UnicodeError) as exc:
            raise MemoryUnavailableError(
                "OTP verification is unavailable."
            ) from exc

        code, remaining, retry_after = map(int, result)

        statuses = {
            0: OTPStatus.EXPIRED,
            1: OTPStatus.VERIFIED,
            2: OTPStatus.INVALID,
            3: OTPStatus.LOCKED,
            4: OTPStatus.INVALID,
        }

        if code not in statuses:
            raise MemoryUnavailableError(
                "Unexpected OTP verification state."
            )

        return OTPVerificationResult(
            status=statuses[code],
            remaining_attempts=max(0, remaining),
            retry_after=max(0, retry_after),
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
            return bool(
                await self.client.delete(challenge_key)
            )

        except RedisError as exc:
            raise MemoryUnavailableError(
                "OTP revocation is unavailable."
            ) from exc

    async def revoke_challenge(
        self,
        owner_id: str,
        purpose: OTPPurpose,
        challenge_id: str,
    ) -> bool:

        if not re.fullmatch(
            r"[0-9a-f]{32}",
            challenge_id,
        ):
            raise MemoryValidationError(
                "Invalid OTP challenge identifier."
            )

        challenge_key, cooldown_key = self.keys(
            owner_id,
            purpose,
        )

        try:
            result = await self.client.eval(
                REVOKE_CHALLENGE_SCRIPT,
                2,
                challenge_key,
                cooldown_key,
                challenge_id,
            )

            return bool(result)

        except RedisError as exc:
            raise MemoryUnavailableError(
                "OTP recovery unavailable."
            ) from exc