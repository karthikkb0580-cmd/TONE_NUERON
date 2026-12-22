from functools import lru_cache

from pydantic import BaseModel, Field

from pydantic_settings import (
    BaseSettings,
    SettingsConfigDict,
)


class AccountEndpointPolicy(BaseModel):
    path: str
    methods: list[str] = Field(
        default_factory=list
    )
    policies: list[str] = Field(
        min_length=1
    )


class AccountSecuritySettings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore",
        case_sensitive=False,
    )

    account_security_enabled: bool = True

    account_default_policies: list[str] = Field(
        default_factory=lambda: ["user_api"],
        min_length=1,
    )

    account_endpoint_policies: list[
        AccountEndpointPolicy
    ] = Field(
        default_factory=lambda: [
            AccountEndpointPolicy(
                path="/api/v1/communication/analyze",
                methods=["POST"],
                policies=["user_ml"],
            ),
            AccountEndpointPolicy(
                path="/api/v1/ai",
                methods=["POST"],
                policies=["user_ml"],
            ),
            AccountEndpointPolicy(
                path="/api/v1/coach",
                methods=["POST"],
                policies=["user_coach"],
            ),
        ]
    )


@lru_cache(maxsize=1)
def get_account_security_settings():
    return AccountSecuritySettings()