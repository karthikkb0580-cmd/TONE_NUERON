import hashlib
import ipaddress

from backend.app.security.api_config import (
    get_api_security_policies,
)
from backend.app.security.multi_bucket import (
    BucketRequirement,
    MultiBucketLimiter,
)


class APISecurityGuard:
    def __init__(
        self,
        limiter: MultiBucketLimiter,
        policies=None,
    ):
        self.limiter = limiter
        self.policies = (
            policies or get_api_security_policies()
        )

    def is_protected(self, path: str) -> bool:
        if path in self.policies.excluded_paths:
            return False

        if path.startswith(
            self.policies.protected_prefix
        ):
            return True

        return any(
            self.matches(path, rule.path)
            for rule in self.policies.endpoints
        )

    def normalize_identity(self, address: str) -> str:
        try:
            address = ipaddress.ip_address(
                address
            ).compressed

        except ValueError:
            address = "unknown"

        return hashlib.sha256(
            address.encode("utf-8")
        ).hexdigest()

    def matches(self, path, pattern):
        if pattern.endswith("/"):
            return path.startswith(pattern)

        return (
            path == pattern
            or path.startswith(pattern + "/")
        )

    def resolve_policies(
        self,
        path: str,
        method: str,
    ) -> list[str]:

        selected = list(
            self.policies.default_policies
        )

        rules = sorted(
            self.policies.endpoints,
            key=lambda rule: len(rule.path),
            reverse=True,
        )

        for rule in rules:
            if not self.matches(path, rule.path):
                continue

            if rule.methods and method.upper() not in rule.methods:
                continue

            selected.extend(rule.policies)

            break

        return list(dict.fromkeys(selected))

    def requirements(
        self,
        path: str,
        method: str,
        address: str,
    ) -> list[BucketRequirement]:

        identity = self.normalize_identity(address)

        requirements = []

        for policy in self.resolve_policies(
            path,
            method,
        ):
            if policy.startswith("global_"):
                scope = "global"
                bucket_identity = "application"

            else:
                scope = "ip"
                bucket_identity = identity

            requirements.append(
                BucketRequirement(
                    scope=scope,
                    identity=bucket_identity,
                    policy_name=policy,
                )
            )

        return requirements

    async def enforce(
        self,
        path: str,
        method: str,
        address: str,
    ):
        return await self.limiter.consume(
            self.requirements(
                path,
                method,
                address,
            )
        )