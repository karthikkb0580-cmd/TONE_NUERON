from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.models.user import User
from backend.app.memory.otp_types import OTPPurpose
from backend.app.services.email_service import send_verification_email
from backend.app.services.redis_authentication import redis_authentication


OTP_PURPOSE = OTPPurpose.EMAIL_VERIFICATION


def lock_user(db: Session, user: User) -> User:
    locked = db.scalar(
        select(User)
        .where(User.id == user.id)
        .with_for_update()
        .execution_options(populate_existing=True)
    )

    if locked is None or not locked.is_active:
        db.rollback()

        raise HTTPException(
            status_code=400,
            detail="Invalid or expired OTP.",
        )

    return locked


def create_email_otp(
    db: Session,
    user: User,
) -> None:
    challenge_id = None
    owner_id = str(user.id)

    try:
        db.flush()
        locked = lock_user(db, user)

        if locked.is_verified:
            db.commit()
            return

        owner_id = str(locked.id)
        challenge_id = redis_authentication.issue(
            owner_id=owner_id,
            purpose=OTP_PURPOSE,
            recipient=locked.email,
            sender=send_verification_email,
        )

        db.commit()

    except Exception:
        try:
            db.rollback()
        finally:
            redis_authentication.safe_revoke(
                owner_id,
                OTP_PURPOSE,
                challenge_id,
            )
        raise


def verify_email_otp(
    db: Session,
    user: User,
    otp: str,
) -> None:
    try:
        locked = lock_user(db, user)

        if locked.is_verified:
            db.commit()
            return

        redis_authentication.verify(
            owner_id=str(locked.id),
            purpose=OTP_PURPOSE,
            otp=otp,
        )

        locked.is_verified = True

        db.commit()

    except Exception:
        db.rollback()
        raise
