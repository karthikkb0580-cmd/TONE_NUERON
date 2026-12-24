from fastapi import APIRouter

from backend.app.schemas.registration import (
    SignupStartRequest,
    SignupStartResponse,
    SignupVerifyRequest,
    SignupVerifyResponse,
)
from backend.app.services.registration_service import (
    registration_service,
)


router = APIRouter(prefix="/signup")


@router.post(
    "/start",
    response_model=SignupStartResponse,
)
def start_signup(data: SignupStartRequest):
    registration_service.start(str(data.email))

    return SignupStartResponse(
        message="Verification code requested. Please check your email."
    )


@router.post(
    "/resend",
    response_model=SignupStartResponse,
)
def resend_signup(data: SignupStartRequest):
    registration_service.start(str(data.email))

    return SignupStartResponse(
        message="Verification code requested. Please check your email."
    )


@router.post(
    "/verify",
    response_model=SignupVerifyResponse,
)
def verify_signup(data: SignupVerifyRequest):
    token, expires_in = registration_service.verify(
        str(data.email),
        data.otp,
    )

    return SignupVerifyResponse(
        registration_token=token,
        expires_in=expires_in,
    )

from fastapi import Depends
from sqlalchemy.orm import Session

from backend.app.database.session import get_db
from backend.app.schemas.registration import SignupCompleteRequest
from backend.app.schemas.session import TokenPairResponse
from backend.app.services.registration_completion import complete_registration


@router.post(
    "/complete",
    response_model=TokenPairResponse,
    status_code=201,
)
def finish_signup(
    data: SignupCompleteRequest,
    db: Session = Depends(get_db),
):
    return complete_registration(
        db,
        data,
    )
