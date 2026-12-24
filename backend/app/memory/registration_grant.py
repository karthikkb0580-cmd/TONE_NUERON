import hashlib
import secrets

from redis.asyncio import Redis
from redis.exceptions import RedisError

from backend.app.memory.config import get_memory_settings
from backend.app.memory.exceptions import MemoryUnavailableError
from backend.app.memory.registration_config import (
    get_registration_settings,
)


CONSUME_REGISTRATION_GRANT = """
local email = redis.call('GET', KEYS[1])

if not email then
    return 0
end

if email ~= ARGV[1] then
    return 0
end

redis.call('DEL', KEYS[1])

return 1
"""


class RegistrationGrantEngine:
    def __init__(self, client: Redis):
        self.client = client
        self.config = get_registration_settings()
        self.prefix = get_memory_settings().memory_key_prefix

    @staticmethod
    def normalize_email(email: str) -> str:
        return email.strip().lower()

    def key(self, token: str) -> str:
        digest = hashlib.sha256(
            token.encode("utf-8")
        ).hexdigest()

        return f"{self.prefix}:registration:grant:{digest}"

    async def issue(self, email: str) -> tuple[str, int]:
        token = secrets.token_urlsafe(
            self.config.registration_token_bytes
        )

        ttl = self.config.registration_grant_ttl

        try:
            created = await self.client.set(
                self.key(token),
                self.normalize_email(email),
                ex=ttl,
                nx=True,
            )

        except RedisError as exc:
            raise MemoryUnavailableError(
                "Registration verification is unavailable."
            ) from exc

        if not created:
            raise MemoryUnavailableError(
                "Unable to create registration grant."
            )

        return token, ttl

    async def consume(
        self,
        email: str,
        token: str,
    ) -> bool:
        try:
            result = await self.client.eval(
                CONSUME_REGISTRATION_GRANT,
                1,
                self.key(token),
                self.normalize_email(email),
            )

        except RedisError as exc:
            raise MemoryUnavailableError(
                "Registration verification is unavailable."
            ) from exc

        return bool(result)
