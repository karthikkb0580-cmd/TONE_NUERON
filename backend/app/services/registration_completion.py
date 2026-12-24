import uuid

from fastapi import HTTPException
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from backend.app.models.user import User, UserPreferences
from backend.app.models.user_profile import UserProfile
from backend.app.schemas.registration import SignupCompleteRequest
from backend.app.services.auth_service import hash_password
from backend.app.services.registration_service import registration_service
from backend.app.services.session_service import create_session


def complete_registration(
    db: Session,
    data: SignupCompleteRequest,
) -> dict:
    email = str(data.email).strip().lower()

    registration_service.consume(
        email,
        data.registration_token,
    )

    try:
        existing_user = db.scalar(
            select(User).where(
                func.lower(User.email) == email
            )
        )

        if existing_user is not None:
            raise HTTPException(
                status_code=409,
                detail="Account already exists. Please sign in or reset your password.",
            )

        user = User(
            id=uuid.uuid4(),
            email=email,
            username=f"user_{uuid.uuid4().hex}",
            password_hash=hash_password(data.password),
            is_verified=True,
            is_active=True,
        )

        db.add(user)
        db.flush()

        profile = UserProfile(
            user_id=user.id,
            display_name=data.full_name,
            phone_number=data.phone_number,
        )

        preferences = UserPreferences(
            user_id=user.id,
        )

        db.add_all([
            profile,
            preferences,
        ])

        db.flush()

        return create_session(
            db,
            user.id,
        )

    except IntegrityError as exc:
        db.rollback()

        raise HTTPException(
            status_code=409,
            detail="Unable to create account. Please sign in or restart registration.",
        ) from exc

    except SQLAlchemyError as exc:
        db.rollback()

        raise HTTPException(
            status_code=503,
            detail="Registration could not be completed. Please sign in if your account was created, or verify your email again.",
        ) from exc

    except Exception:
        db.rollback()
        raise
