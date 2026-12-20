from functools import lru_cache
from pathlib import Path

import yaml
from pydantic import BaseModel, ConfigDict, Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class EndpointPolicy(BaseModel):
    model_config = ConfigDict(extra="forbid")

    path: str
    methods: list[str] = Field(default_factory=list)
    policies: list[str] = Field(min_length=1)


class APISecurityPolicies(BaseModel):
    model_config = ConfigDict(extra="forbid")

    version: int = Field(ge=1)
    protected_prefix: str
    excluded_paths: list[str]
    default_policies: list[str]
    endpoints: list[EndpointPolicy]


class APISecuritySettings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore",
        case_sensitive=False,
    )

    api_security_enabled: bool = True

    api_security_policy_file: Path = (
        Path(__file__).resolve().parent
        / "configs"
        / "api_policies.yaml"
    )

    api_security_redis_timeout: float = Field(
        default=2,
        gt=0,
        le=30,
    )


@lru_cache(maxsize=1)
def get_api_security_settings():
    return APISecuritySettings()


@lru_cache(maxsize=1)
def get_api_security_policies():
    config = get_api_security_settings()

    with config.api_security_policy_file.open(
        encoding="utf-8"
    ) as file:
        data = yaml.safe_load(file)

    return APISecurityPolicies.model_validate(data)