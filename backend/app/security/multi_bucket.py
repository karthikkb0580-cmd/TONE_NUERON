import math
from dataclasses import dataclass

from redis.exceptions import RedisError

from backend.app.security.exceptions import (
    SecurityUnavailableError,
    SecurityValidationError,
)
from backend.app.security.multi_bucket_script import (
    MULTI_BUCKET_SCRIPT,
)
from backend.app.security.token_bucket import TokenBucket


@dataclass(frozen=True)
class BucketRequirement:
    scope: str
    identity: str
    policy_name: str
    cost: float | None = None


@dataclass(frozen=True)
class BucketDecision:
    scope: str
    policy_name: str
    remaining: float
    retry_after: int
    cost: float


@dataclass(frozen=True)
class MultiBucketResult:
    allowed: bool
    retry_after: int
    decisions: tuple[BucketDecision, ...]


class MultiBucketLimiter:
    def __init__(self, bucket: TokenBucket):
        self.bucket = bucket
        self.client = bucket.client
        self.settings = bucket.settings

    async def consume(
        self,
        requirements: list[BucketRequirement],
    ) -> MultiBucketResult:
        if not requirements:
            raise SecurityValidationError("At least one bucket is required")

        if len(requirements) > self.settings.security_max_buckets_per_request:
            raise SecurityValidationError("Too many security buckets")

        keys = []

        arguments = [self.settings.security_bucket_min_ttl]

        resolved_costs = []

        for requirement in requirements:
            policy = self.bucket.get_policy(requirement.policy_name)

            cost = policy.cost if requirement.cost is None else requirement.cost

            if (
                isinstance(cost, bool)
                or not isinstance(cost, (int, float))
                or not math.isfinite(cost)
                or cost <= 0
                or cost > policy.capacity
            ):
                raise SecurityValidationError("Invalid token cost")

            key = self.bucket.build_key(
                requirement.scope,
                requirement.identity,
                requirement.policy_name,
            )

            if key in keys:
                raise SecurityValidationError("Duplicate security bucket")

            keys.append(key)

            arguments.extend(
                [
                    policy.capacity,
                    policy.refill_rate,
                    cost,
                ]
            )

            resolved_costs.append(cost)

        try:
            result = await self.client.eval(
                MULTI_BUCKET_SCRIPT,
                len(keys),
                *keys,
                *arguments,
            )

        except RedisError as exc:
            raise SecurityUnavailableError(
                "Multi-bucket security service unavailable"
            ) from exc

        decisions = []

        for index, requirement in enumerate(requirements):
            offset = 2 + index * 2

            decisions.append(
                BucketDecision(
                    scope=requirement.scope,
                    policy_name=requirement.policy_name,
                    remaining=max(
                        0.0,
                        float(result[offset]),
                    ),
                    retry_after=max(
                        0,
                        int(result[offset + 1]),
                    ),
                    cost=resolved_costs[index],
                )
            )

        return MultiBucketResult(
            allowed=bool(result[0]),
            retry_after=max(0, int(result[1])),
            decisions=tuple(decisions),
        )
