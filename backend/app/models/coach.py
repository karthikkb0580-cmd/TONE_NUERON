"""Coach data is isolated from the account's public profile."""

from datetime import UTC, date, datetime
from uuid import UUID, uuid4

from sqlalchemy import JSON, DateTime, ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from backend.app.database.session import Base


def now():
    return datetime.now(UTC)


class CoachProfile(Base):
    __tablename__ = "coach_profiles"
    user_id: Mapped[UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), primary_key=True
    )
    role: Mapped[str]
    goal: Mapped[str]
    languages: Mapped[list] = mapped_column(JSON)
    recipients: Mapped[list] = mapped_column(JSON)
    recipient_culture: Mapped[str | None]
    preferred_lesson_length: Mapped[str]
    retention_days: Mapped[int]
    onboarding_done: Mapped[bool] = mapped_column(default=True)


class Owned:
    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    user_id: Mapped[UUID] = mapped_column(
        ForeignKey("coach_profiles.user_id", ondelete="CASCADE"), index=True
    )


class MistakePattern(Owned, Base):
    __tablename__ = "coach_mistake_patterns"
    __table_args__ = (UniqueConstraint("user_id", "pattern"),)
    pattern: Mapped[str]
    count: Mapped[int]
    last_seen: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    mastered: Mapped[bool] = mapped_column(default=False)


class Situation(Owned, Base):
    __tablename__ = "coach_upcoming_situations"
    type: Mapped[str]
    date: Mapped[date]
    recipient: Mapped[str]
    recipient_culture: Mapped[str | None]
    notes: Mapped[str | None]
    pattern: Mapped[str]


class Lesson(Owned, Base):
    __tablename__ = "coach_lessons"
    __table_args__ = (UniqueConstraint("user_id", "dedup_key"),)
    dedup_key: Mapped[str]
    type: Mapped[str]
    pattern: Mapped[str]
    source_event_id: Mapped[UUID | None]
    action: Mapped[str | None]
    situation_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("coach_upcoming_situations.id", ondelete="CASCADE")
    )
    difficulty: Mapped[int]
    status: Mapped[str] = mapped_column(default="new")
    explanation: Mapped[str]
    bad_example: Mapped[str | None]
    better_example: Mapped[str]
    quiz: Mapped[list] = mapped_column(JSON)
    expires_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)


class QuizResult(Owned, Base):
    __tablename__ = "coach_quiz_results"
    lesson_id: Mapped[UUID] = mapped_column(
        ForeignKey("coach_lessons.id", ondelete="CASCADE"), index=True
    )
    score: Mapped[float]
    passed: Mapped[bool]
    attempted_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)


class Progress(Base):
    __tablename__ = "coach_progress"
    user_id: Mapped[UUID] = mapped_column(
        ForeignKey("coach_profiles.user_id", ondelete="CASCADE"), primary_key=True
    )
    xp: Mapped[int] = mapped_column(default=0)
    streak_days: Mapped[int] = mapped_column(default=0)
    last_active_date: Mapped[date | None]
