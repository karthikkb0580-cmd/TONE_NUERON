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

        address = (
            request.client.host
            if request.client
            else "unknown"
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

            logger.warning(
                "ToneShield request limit exceeded"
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