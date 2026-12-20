from functools import lru_cache

from pydantic import Field
from pydantic_settings import (
    BaseSettings,
    SettingsConfigDict,
)


class IdentitySecuritySettings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore",
        case_sensitive=False,
    )

    security_trusted_proxies: list[str] = Field(
        default_factory=list,
    )


@lru_cache(maxsize=1)
def get_identity_security_settings():
    return IdentitySecuritySettings()