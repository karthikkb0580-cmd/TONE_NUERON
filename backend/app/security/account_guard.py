import asyncio
import logging

from uuid import UUID

from fastapi import HTTPException, Request

from backend.app.security.api_config import (
    get_api_security_settings,
)

from backend.app.security.exceptions import (
    SecurityError,
)

from backend.app.security.multi_bucket import (
    BucketRequirement,
)

from backend.app.security.account_config import (
    get_account_security_settings,
)


logger = logging.getLogger(__name__)


class AccountSecurityGuard:
    def __init__(
        self,
        limiter,
        config=None,
    ):
        self.limiter = limiter
        self.config = (
            config or get_account_security_settings()
        )

    def resolve_policies(
        self,
        path: str,
        method: str,
    ) -> list[str]:

        policies = list(
            self.config.account_default_policies
        )

        rules = sorted(
            self.config.account_endpoint_policies,
            key=lambda rule: len(rule.path),
            reverse=True,
        )

        for rule in rules:
            matches = (
                path == rule.path
                or path.startswith(rule.path.rstrip("/") + "/")
            )

            if not matches:
                continue

            if rule.methods and method.upper() not in rule.methods:
                continue

            policies.extend(rule.policies)
            break

        return list(dict.fromkeys(policies))

    def requirements(
        self,
        user_id: UUID,
        path: str,
        method: str,
    ):
        identity = str(UUID(str(user_id)))

        return [
            BucketRequirement(
                scope="user",
                identity=identity,
                policy_name=policy,
            )
            for policy in self.resolve_policies(
                path,
                method,
            )
        ]

    async def enforce(
        self,
        user_id: UUID,
        path: str,
        method: str,
    ):
        return await self.limiter.consume(
            self.requirements(
                user_id,
                path,
                method,
            )
        )

async def enforce_account_security(
    request: Request,
    user_id: UUID,
):
    api_config = get_api_security_settings()
    account_config = get_account_security_settings()

    if not api_config.api_security_enabled:
        return

    if not account_config.account_security_enabled:
        return

    identity = str(UUID(str(user_id)))

    enforced_identity = getattr(
        request.state,
        "tone_shield_enforced_identity",
        None,
    )

    if enforced_identity == identity:
        return

    if enforced_identity is not None:
        raise HTTPException(
            status_code=403,
            detail="Conflicting authenticated identity.",
        )

    guard = getattr(
        request.app.state,
        "tone_shield_account_guard",
        None,
    )

    if guard is None:
        raise HTTPException(
            status_code=503,
            detail="Account security unavailable.",
        )

    try:
        decision = await asyncio.wait_for(
            guard.enforce(
                user_id=user_id,
                path=request.url.path,
                method=request.method,
            ),
            timeout=api_config.api_security_redis_timeout,
        )

    except (SecurityError, TimeoutError):
        logger.error(
            "Account security enforcement unavailable"
        )

        raise HTTPException(
            status_code=503,
            detail="Account security temporarily unavailable.",
        )

    if not decision.allowed:
        retry_after = max(
            1,
            decision.retry_after,
        )

        logger.warning(
            "Account security limit exceeded"
        )

        raise HTTPException(
            status_code=429,
            detail="Account request limit exceeded.",
            headers={
                "Retry-After": str(retry_after),
            },
        )

    request.state.tone_shield_enforced_identity = identity
