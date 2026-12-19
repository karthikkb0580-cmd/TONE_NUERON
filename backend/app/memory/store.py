import json
import re

from redis.asyncio import Redis
from redis.exceptions import RedisError

from backend.app.memory.config import (
    MemorySettings,
    get_memory_settings,
)
from backend.app.memory.exceptions import (
    MemorySerializationError,
    MemoryUnavailableError,
    MemoryValidationError,
)


class MemoryStore:
    def __init__(
        self,
        client: Redis,
        config: MemorySettings | None = None,
    ):
        self.client = client
        self.config = config or get_memory_settings()

    def build_key(
        self,
        namespace: str,
        owner_id: str,
        identifier: str,
    ) -> str:

        components = (namespace, owner_id, identifier)

        for component in components:
            if not re.fullmatch(
                r"[a-zA-Z0-9_.-]{1,128}",
                component,
            ):
                raise MemoryValidationError("Invalid memory key component.")

        return ":".join(
            (
                self.config.memory_key_prefix,
                namespace,
                owner_id,
                identifier,
            )
        )

    def validate_ttl(self, ttl: int) -> None:
        if type(ttl) is not int or ttl <= 0:
            raise MemoryValidationError("Memory expiration must be a positive integer.")

    def serialize(self, value) -> str:
        try:
            payload = json.dumps(
                value,
                ensure_ascii=False,
                separators=(",", ":"),
                allow_nan=False,
            )

        except (TypeError, ValueError) as exc:
            raise MemorySerializationError(
                "Memory value cannot be serialized."
            ) from exc

        if len(payload.encode("utf-8")) > (self.config.memory_max_value_bytes):
            raise MemoryValidationError(
                "Memory value exceeds the configured size limit."
            )

        return payload

    def deserialize(self, payload: str | None):
        if payload is None:
            return None

        try:
            return json.loads(payload)

        except (TypeError, ValueError) as exc:
            raise MemorySerializationError(
                "Stored memory contains invalid data."
            ) from exc

    async def write(
        self,
        namespace: str,
        owner_id: str,
        identifier: str,
        value,
        ttl: int,
    ) -> bool:

        self.validate_ttl(ttl)

        key = self.build_key(
            namespace,
            owner_id,
            identifier,
        )

        payload = self.serialize(value)

        try:
            return bool(
                await self.client.set(
                    key,
                    payload,
                    ex=ttl,
                )
            )

        except RedisError as exc:
            raise MemoryUnavailableError("Memory write failed.") from exc

    async def read(
        self,
        namespace: str,
        owner_id: str,
        identifier: str,
    ):

        key = self.build_key(
            namespace,
            owner_id,
            identifier,
        )

        try:
            payload = await self.client.get(key)

        except RedisError as exc:
            raise MemoryUnavailableError("Memory read failed.") from exc

        return self.deserialize(payload)

    async def consume(
        self,
        namespace: str,
        owner_id: str,
        identifier: str,
    ):

        key = self.build_key(
            namespace,
            owner_id,
            identifier,
        )

        try:
            payload = await self.client.getdel(key)

        except RedisError as exc:
            raise MemoryUnavailableError("Memory consumption failed.") from exc

        return self.deserialize(payload)

    async def delete(
        self,
        namespace: str,
        owner_id: str,
        identifier: str,
    ) -> bool:

        key = self.build_key(
            namespace,
            owner_id,
            identifier,
        )

        try:
            return bool(await self.client.delete(key))

        except RedisError as exc:
            raise MemoryUnavailableError("Memory deletion failed.") from exc

    async def exists(
        self,
        namespace: str,
        owner_id: str,
        identifier: str,
    ) -> bool:

        key = self.build_key(
            namespace,
            owner_id,
            identifier,
        )

        try:
            return bool(await self.client.exists(key))

        except RedisError as exc:
            raise MemoryUnavailableError("Memory existence check failed.") from exc

    async def remaining_ttl(
        self,
        namespace: str,
        owner_id: str,
        identifier: str,
    ) -> int:

        key = self.build_key(
            namespace,
            owner_id,
            identifier,
        )

        try:
            return await self.client.ttl(key)

        except RedisError as exc:
            raise MemoryUnavailableError("Memory expiration check failed.") from exc

    async def renew(
        self,
        namespace: str,
        owner_id: str,
        identifier: str,
        ttl: int,
    ) -> bool:

        if namespace not in {"context", "meeting"}:
            raise MemoryValidationError("This memory namespace cannot be renewed.")

        self.validate_ttl(ttl)

        key = self.build_key(
            namespace,
            owner_id,
            identifier,
        )

        try:
            return bool(await self.client.expire(key, ttl))

        except RedisError as exc:
            raise MemoryUnavailableError("Memory renewal failed.") from exc
