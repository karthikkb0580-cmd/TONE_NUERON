from fastapi import HTTPException
from sqlalchemy import update
from sqlalchemy.orm import Session

from backend.app.models.user import User
from backend.app.models.refresh_token import RefreshToken
from backend.app.memory.otp_types import OTPPurpose
from backend.app.services.auth_service import hash_password
from backend.app.services.email_service import send_password_reset_email
from backend.app.services.otp_service import lock_user
from backend.app.services.redis_authentication import redis_authentication


RESET_PURPOSE = OTPPurpose.PASSWORD_RESET


def create_password_reset_otp(
    db: Session,
    user: User,
) -> None:
    challenge_id = None
    owner_id = str(user.id)

    try:
        locked = lock_user(db, user)

        if not locked.is_verified:
            db.rollback()
            return

        owner_id = str(locked.id)
        challenge_id = redis_authentication.issue(
            owner_id=owner_id,
            purpose=RESET_PURPOSE,
            recipient=locked.email,
            sender=send_password_reset_email,
        )

        db.commit()

    except Exception:
        try:
            db.rollback()
        finally:
            redis_authentication.safe_revoke(
                owner_id,
                RESET_PURPOSE,
                challenge_id,
            )
        raise


def reset_password(
    db: Session,
    user: User,
    otp: str,
    new_password: str,
) -> None:
    try:
        locked = lock_user(db, user)

        if not locked.is_verified:
            raise HTTPException(
                status_code=400,
                detail="Invalid or expired reset code.",
            )

        redis_authentication.verify(
            owner_id=str(locked.id),
            purpose=RESET_PURPOSE,
            otp=otp,
        )

        locked.password_hash = hash_password(new_password)

        db.execute(
            update(RefreshToken)
            .where(RefreshToken.user_id == locked.id)
            .values(is_revoked=True)
        )

        db.commit()

    except Exception:
        db.rollback()
        raise
