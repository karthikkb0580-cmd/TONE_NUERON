import hashlib
import math
import re
from dataclasses import dataclass

from redis.asyncio import Redis
from redis.exceptions import RedisError

from backend.app.security.config import (
    BucketPolicy,
    SecurityPolicies,
    SecuritySettings,
    get_security_policies,
    get_security_settings,
)
from backend.app.security.exceptions import (
    SecurityPolicyError,
    SecurityUnavailableError,
    SecurityValidationError,
)
from backend.app.security.scripts import (
    TOKEN_BUCKET_SCRIPT,
)


@dataclass(frozen=True)
class TokenBucketResult:
    allowed: bool
    remaining: float
    retry_after: int
    expires_in: int
    capacity: float
    cost: float


class TokenBucket:
    def __init__(
        self,
        client: Redis,
        settings: SecuritySettings | None = None,
        policies: SecurityPolicies | None = None,
    ):
        self.client = client

        self.settings = settings or get_security_settings()

        self.policies = policies or get_security_policies()

    def get_policy(
        self,
        policy_name: str,
    ) -> BucketPolicy:
        policy = self.policies.policies.get(policy_name)

        if policy is None:
            raise SecurityPolicyError(f"Unknown security policy: {policy_name}")

        return policy

    def build_key(
        self,
        scope: str,
        identity: str,
        policy_name: str,
    ) -> str:
        if not re.fullmatch(
            r"[a-zA-Z0-9_.-]{1,64}",
            scope,
        ):
            raise SecurityValidationError("Invalid bucket scope")

        if not re.fullmatch(
            r"[a-zA-Z0-9_.-]{1,64}",
            policy_name,
        ):
            raise SecurityValidationError("Invalid policy name")

        if not isinstance(identity, str) or not identity.strip() or len(identity) > 512:
            raise SecurityValidationError("Invalid bucket identity")

        identity_hash = hashlib.sha256(identity.encode("utf-8")).hexdigest()

        return (
            f"{self.settings.security_key_prefix}"
            f":bucket:{scope}"
            f":{policy_name}"
            f":{identity_hash}"
        )

    async def consume(
        self,
        scope: str,
        identity: str,
        policy_name: str,
        cost: float | None = None,
    ) -> TokenBucketResult:
        policy = self.get_policy(policy_name)

        request_cost = policy.cost if cost is None else cost

        if (
            isinstance(request_cost, bool)
            or not isinstance(
                request_cost,
                (int, float),
            )
            or not math.isfinite(request_cost)
            or request_cost <= 0
            or request_cost > policy.capacity
        ):
            raise SecurityValidationError("Invalid token cost")

        key = self.build_key(
            scope,
            identity,
            policy_name,
        )

        try:
            result = await self.client.eval(
                TOKEN_BUCKET_SCRIPT,
                1,
                key,
                policy.capacity,
                policy.refill_rate,
                request_cost,
                self.settings.security_bucket_min_ttl,
            )

        except RedisError as exc:
            raise SecurityUnavailableError("Rate limiting service unavailable") from exc

        return TokenBucketResult(
            allowed=bool(result[0]),
            remaining=max(
                0.0,
                float(result[1]),
            ),
            retry_after=max(
                0,
                int(result[2]),
            ),
            expires_in=max(
                0,
                int(result[3]),
            ),
            capacity=policy.capacity,
            cost=request_cost,
        )
