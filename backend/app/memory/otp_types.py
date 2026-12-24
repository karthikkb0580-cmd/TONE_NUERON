from enum import StrEnum

from pydantic import BaseModel, Field


class OTPPurpose(StrEnum):
    EMAIL_VERIFICATION = "email_verification"
    PASSWORD_RESET = "password_reset"
    SIGNUP_VERIFICATION = "signup_verification"


class OTPStatus(StrEnum):
    ISSUED = "issued"
    VERIFIED = "verified"
    INVALID = "invalid"
    EXPIRED = "expired"
    LOCKED = "locked"
    COOLDOWN = "cooldown"


class OTPVerificationResult(BaseModel):
    status: OTPStatus

    remaining_attempts: int = Field(
        default=0,
        ge=0,
    )

    retry_after: int = Field(
        default=0,
        ge=0,
    )

    @property
    def verified(self) -> bool:
        return self.status == OTPStatus.VERIFIED