from functools import lru_cache
from pathlib import Path

import yaml
from pydantic import BaseModel, ConfigDict, Field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class BucketPolicy(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        allow_inf_nan=False,
        frozen=True,
    )

    capacity: float = Field(gt=0, le=1000000)

    refill_rate: float = Field(
        ge=0.0001,
        le=100000,
    )

    cost: float = Field(
        gt=0,
        le=1000000,
    )

    @model_validator(mode="after")
    def validate_cost(self):
        if self.cost > self.capacity:
            raise ValueError("Token cost cannot exceed bucket capacity")

        return self


class SecurityPolicies(BaseModel):
    model_config = ConfigDict(extra="forbid")

    version: int = Field(ge=1)

    policies: dict[str, BucketPolicy] = Field(
        min_length=1,
    )


class SecuritySettings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore",
        case_sensitive=False,
    )

    security_key_prefix: str = Field(
        default="tone_neuron:security",
        min_length=1,
        max_length=128,
    )

    security_policy_file: Path = (
        Path(__file__).resolve().parent / "configs" / "policies.yaml"
    )

    security_bucket_min_ttl: int = Field(
        default=60,
        ge=1,
    )

    security_max_buckets_per_request: int = Field(
        default=8,
        ge=1,
        le=32,
    )


@lru_cache
def get_security_settings() -> SecuritySettings:
    return SecuritySettings()


@lru_cache
def get_security_policies() -> SecurityPolicies:
    settings = get_security_settings()

    with settings.security_policy_file.open(
        encoding="utf-8",
    ) as file:
        data = yaml.safe_load(file)

    return SecurityPolicies.model_validate(data)
