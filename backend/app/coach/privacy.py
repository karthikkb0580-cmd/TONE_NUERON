from fastapi.encoders import jsonable_encoder
from sqlalchemy import select

from backend.app.models.coach import (
    CoachProfile,
    Lesson,
    MistakePattern,
    Progress,
    QuizResult,
    Situation,
    now,
)

from .generation import expire_examples, masked


def clean(values):
    return {
        key: masked(value)
        if isinstance(value, str)
        else list(map(masked, value))
        if isinstance(value, list)
        else value
        for key, value in values.items()
    }


def snapshot(db, uid):
    def serialize(row):
        return {c.name: getattr(row, c.name) for c in row.__table__.columns}

    profile = db.get(CoachProfile, uid)
    if not profile:
        return None
    expire_examples(db, now(), uid)
    result = {
        "profile": serialize(profile),
        "progress": serialize(db.get(Progress, uid)),
    }
    for key, model in (
        ("patterns", MistakePattern),
        ("situations", Situation),
        ("lessons", Lesson),
        ("quiz_results", QuizResult),
    ):
        result[key] = [
            serialize(row) for row in db.scalars(select(model).filter_by(user_id=uid))
        ]
    for lesson in result["lessons"]:
        # Answer keys are application data, never part of the user's history.
        lesson["quiz"] = [
            {k: v for k, v in q.items() if k != "answer"} for q in lesson["quiz"]
        ]
    return jsonable_encoder(result)
