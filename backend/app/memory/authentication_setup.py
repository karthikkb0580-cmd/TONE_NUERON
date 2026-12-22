from contextlib import asynccontextmanager

from backend.app.services.redis_authentication import (
    active_redis_client,
    redis_authentication,
)


class AuthenticationRedisMiddleware:
    def __init__(self, app, application):
        self.app = app
        self.application = application

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        client = getattr(
            self.application.state,
            "authentication_redis",
            None,
        )

        token = active_redis_client.set(client)

        try:
            await self.app(scope, receive, send)
        finally:
            active_redis_client.reset(token)


def configure_authentication_redis(app):
    previous_lifespan = app.router.lifespan_context

    @asynccontextmanager
    async def authentication_lifespan(application):
        async with redis_authentication.connection_scope() as client:
            application.state.authentication_redis = client

            try:
                async with previous_lifespan(application) as state:
                    yield state
            finally:
                application.state.authentication_redis = None

    app.router.lifespan_context = authentication_lifespan

    app.add_middleware(
        AuthenticationRedisMiddleware,
        application=app,
    )
