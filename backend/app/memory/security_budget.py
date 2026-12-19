import re
from dataclasses import dataclass
from enum import StrEnum

from redis.asyncio import Redis
from redis.exceptions import RedisError

from backend.app.memory.config import get_memory_settings
from backend.app.memory.exceptions import (
    MemoryUnavailableError,
    MemoryValidationError,
)
from backend.app.memory.otp_types import OTPPurpose
from backend.app.memory.security_config import (
    OTPSecuritySettings,
    get_otp_security_settings,
)
from backend.app.memory.security_scripts import (
    CONSUME_BUDGET_SCRIPT,
    READ_BUDGET_SCRIPT,
)


class BudgetType(StrEnum):
    VERIFICATION = "verification"
    ISSUANCE = "issuance"


@dataclass(frozen=True)
class BudgetResult:
    allowed: bool
    remaining: int
    retry_after: int


class OTPSecurityBudget:
    def __init__(
        self,
        client: Redis,
        config: OTPSecuritySettings | None = None,
        prefix: str | None = None,
    ):
        self.client = client
        self.config = config or get_otp_security_settings()
        self.prefix = prefix or get_memory_settings().memory_key_prefix

    def key(
        self,
        owner_id: str,
        purpose: OTPPurpose,
        budget_type: BudgetType,
    ) -> str:
        if not re.fullmatch(
            r"[a-zA-Z0-9_.-]{1,128}",
            owner_id,
        ):
            raise MemoryValidationError("Invalid security budget owner")

        purpose = OTPPurpose(purpose)
        budget_type = BudgetType(budget_type)

        scope = f"{owner_id}:{purpose.value}"

        return f"{self.prefix}:otp:{{{scope}}}:budget:{budget_type.value}"

    def policy(
        self,
        budget_type: BudgetType,
    ) -> tuple[int, int]:
        budget_type = BudgetType(budget_type)

        if budget_type == BudgetType.VERIFICATION:
            return (
                self.config.otp_max_cumulative_attempts,
                self.config.otp_attempt_window_seconds,
            )

        return (
            self.config.otp_max_issuances,
            self.config.otp_issuance_window_seconds,
        )

    async def consume(
        self,
        owner_id: str,
        purpose: OTPPurpose,
        budget_type: BudgetType,
    ) -> BudgetResult:
        key = self.key(
            owner_id,
            purpose,
            budget_type,
        )

        limit, window = self.policy(budget_type)

        try:
            result = await self.client.eval(
                CONSUME_BUDGET_SCRIPT,
                1,
                key,
                limit,
                window,
            )
        except RedisError as exc:
            raise MemoryUnavailableError("OTP security budget unavailable") from exc

        return BudgetResult(
            allowed=bool(result[0]),
            remaining=max(0, int(result[1])),
            retry_after=(max(0, int(result[2])) if not result[0] else 0),
        )

    async def inspect(
        self,
        owner_id: str,
        purpose: OTPPurpose,
        budget_type: BudgetType,
    ) -> BudgetResult:
        key = self.key(
            owner_id,
            purpose,
            budget_type,
        )

        limit, _ = self.policy(budget_type)

        try:
            result = await self.client.eval(
                READ_BUDGET_SCRIPT,
                1,
                key,
                limit,
            )
        except RedisError as exc:
            raise MemoryUnavailableError("OTP security budget unavailable") from exc

        return BudgetResult(
            allowed=bool(result[0]),
            remaining=max(0, int(result[1])),
            retry_after=(max(0, int(result[2])) if not result[0] else 0),
        )
