from contextlib import asynccontextmanager

from redis.asyncio import Redis

from backend.app.core.config import settings
from backend.app.security.api_config import (
    get_api_security_settings,
    get_api_security_policies,
)
from backend.app.security.api_guard import APISecurityGuard
from backend.app.security.api_middleware import ToneShieldMiddleware
from backend.app.security.multi_bucket import MultiBucketLimiter
from backend.app.security.token_bucket import TokenBucket


def configure_tone_shield(app):
    config = get_api_security_settings()
    policies = get_api_security_policies()

    client = Redis.from_url(
        settings.REDIS_URL,
        decode_responses=True,
        socket_timeout=config.api_security_redis_timeout,
        socket_connect_timeout=config.api_security_redis_timeout,
    )

    bucket = TokenBucket(client)
    limiter = MultiBucketLimiter(bucket)

    names = set(policies.default_policies)

    for endpoint in policies.endpoints:
        names.update(endpoint.policies)

    for name in names:
        bucket.get_policy(name)

    guard = APISecurityGuard(
        limiter,
        policies,
    )

    app.state.tone_shield_redis = client
    app.state.tone_shield_guard = guard

    app.add_middleware(
        ToneShieldMiddleware,
        guard=guard,
        config=config,
    )

    previous_lifespan = app.router.lifespan_context

    @asynccontextmanager
    async def security_lifespan(application):
        try:
            async with previous_lifespan(application) as state:
                yield state
        finally:
            await client.aclose()

    app.router.lifespan_context = security_lifespan