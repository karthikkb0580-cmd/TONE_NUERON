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
        user = db.scalar(
            select(User)
            .where(func.lower(User.email) == email)
            .with_for_update()
        )

        if user is not None:
            if not user.is_active:
                raise HTTPException(
                    status_code=403,
                    detail="Account is disabled.",
                )

            if user.is_verified:
                raise HTTPException(
                    status_code=409,
                    detail="Account already exists. Please sign in.",
                )

            user.password_hash = hash_password(data.password)
            user.is_verified = True

        else:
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

        profile = db.scalar(
            select(UserProfile).where(
                UserProfile.user_id == user.id
            )
        )

        if profile is None:
            profile = UserProfile(
                user_id=user.id,
                display_name=data.full_name,
                phone_number=data.phone_number,
            )

            db.add(profile)

        else:
            profile.display_name = data.full_name
            profile.phone_number = data.phone_number

        preferences = db.scalar(
            select(UserPreferences).where(
                UserPreferences.user_id == user.id
            )
        )

        if preferences is None:
            db.add(
                UserPreferences(user_id=user.id)
            )

        db.flush()

        return create_session(db, user.id)

    except IntegrityError as exc:
        db.rollback()

        raise HTTPException(
            status_code=409,
            detail="Unable to complete registration. Please restart signup.",
        ) from exc

    except SQLAlchemyError as exc:
        db.rollback()

        raise HTTPException(
            status_code=503,
            detail="Registration temporarily unavailable.",
        ) from exc

    except Exception:
        db.rollback()
        raise
