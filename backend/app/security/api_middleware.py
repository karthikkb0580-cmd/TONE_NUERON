from backend.app.security.client_identity import ClientIdentityResolver
from backend.app.security.identity_config import get_identity_security_settings

import asyncio
import logging

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse

from backend.app.security.api_config import (
    get_api_security_settings,
)
from backend.app.security.exceptions import SecurityError


logger = logging.getLogger(__name__)


class ToneShieldMiddleware(BaseHTTPMiddleware):
    def __init__(
        self,
        app,
        guard,
        config=None,
    ):
        super().__init__(app)

        self.guard = guard

        self.identity_resolver = ClientIdentityResolver(
            get_identity_security_settings().security_trusted_proxies
        )

        self.config = (
            config or get_api_security_settings()
        )

    async def dispatch(
        self,
        request,
        call_next,
    ):
        if not self.config.api_security_enabled:
            return await call_next(request)

        if request.method == "OPTIONS":
            return await call_next(request)

        if not self.guard.is_protected(
            request.url.path
        ):
            return await call_next(request)

        peer = (
            request.client.host
            if request.client
            else "unknown"
        )

        forwarded = request.headers.getlist(
            "x-forwarded-for"
        )

        address = self.identity_resolver.resolve(
            peer,
            forwarded[0] if len(forwarded) == 1 else None,
        )

        try:
            decision = await asyncio.wait_for(
                self.guard.enforce(
                    path=request.url.path,
                    method=request.method,
                    address=address,
                ),
                timeout=self.config.api_security_redis_timeout,
            )

        except (SecurityError, TimeoutError):
            logger.error(
                "ToneShield enforcement unavailable"
            )

            return JSONResponse(
                status_code=503,
                content={
                    "detail": "Security service temporarily unavailable.",
                    "code": "SECURITY_UNAVAILABLE",
                },
            )

        if not decision.allowed:
            retry_after = max(
                1,
                decision.retry_after,
            )

            exhausted = [
                item.policy_name
                for item in decision.decisions
                if item.retry_after > 0
            ]

            logger.warning(
                "ToneShield request limit exceeded: policies=%s retry_after=%s",
                exhausted,
                retry_after,
            )

            return JSONResponse(
                status_code=429,
                headers={
                    "Retry-After": str(retry_after),
                },
                content={
                    "detail": "Too many requests.",
                    "code": "RATE_LIMIT_EXCEEDED",
                    "retry_after": retry_after,
                },
            )

        return await call_next(request)