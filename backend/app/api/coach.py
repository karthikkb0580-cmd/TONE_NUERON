from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Response
from fastapi.encoders import jsonable_encoder
from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from backend.app.api.auth import get_current_user
from backend.app.coach.generation import (
    TEMPLATES,
    create_lesson,
    expire_examples,
    masked,
    present,
    suggested_example,
)
from backend.app.coach.privacy import clean, snapshot
from backend.app.coach.progress import complete, weekly
from backend.app.coach.selection import candidates, choose, ranking
from backend.app.coach.settings import RULES
from backend.app.coach.tracking import record, verify
from backend.app.database.session import get_db
from backend.app.models.coach import (
    CoachProfile,
    Lesson,
    MistakePattern,
    Progress,
    Situation,
    now,
)
from backend.app.models.user import User
from backend.app.schemas.coach import (
    Completion,
    Decision,
    ExamplePatch,
    Onboarding,
    ProfilePatch,
    SituationInput,
)

DB = Annotated[Session, Depends(get_db)]
Current = Annotated[User, Depends(get_current_user)]


def private(response: Response):
    response.headers["Cache-Control"] = "no-store"


router = APIRouter(prefix="/coach", tags=["Coach"], dependencies=[Depends(private)])


def enrolled(db: DB, user: Current):
    profile = db.scalar(
        select(CoachProfile).filter_by(user_id=user.id).with_for_update()
    )
    if not profile:
        raise HTTPException(404, "Complete coaching onboarding first.")
    expire_examples(db, now(), user.id)
    return profile


Profile = Annotated[CoachProfile, Depends(enrolled)]


def save(db, data):
    result = jsonable_encoder(data)
    db.commit()
    return result


@router.post("/onboarding", status_code=201)
def onboard(data: Onboarding, db: DB, user: Current):
    db.scalar(select(User.id).filter_by(id=user.id).with_for_update())
    if db.get(CoachProfile, user.id):
        raise HTTPException(409, "Already enrolled. Edit your profile instead.")
    profile = CoachProfile(user_id=user.id, **clean(data.model_dump()))
    db.add(profile)
    db.flush()
    db.add(Progress(user_id=user.id))
    return save(db, profile)


@router.get("/profile")
def profile_data(db: DB, profile: Profile):
    return save(db, snapshot(db, profile.user_id))


@router.patch("/profile")
def patch_profile(data: ProfilePatch, db: DB, profile: Profile):
    for field, value in clean(data.model_dump(exclude_unset=True)).items():
        setattr(profile, field, value)
    if data.retention_days is not None:
        expire_examples(db, now(), profile.user_id, data.retention_days)
    return save(db, profile)


@router.delete("/profile/data")
def forget(db: DB, profile: Profile):
    db.delete(profile)
    return save(db, {"deleted": True})


@router.patch("/lessons/{lesson_id}/example")
def edit_example(lesson_id: UUID, data: ExamplePatch, db: DB, profile: Profile):
    row = db.scalar(select(Lesson).filter_by(id=lesson_id, user_id=profile.user_id))
    if row is None or not row.bad_example:
        raise HTTPException(404, "No retained example for this lesson.")
    # Update copied excerpts without extending their original retention window.
    matches = db.scalars(
        select(Lesson).filter_by(
            user_id=profile.user_id,
            source_event_id=row.source_event_id,
            bad_example=row.bad_example,
        )
    ).all()
    for item in matches:
        item.bad_example = (
            masked(data.text)[: RULES["excerpt_length"]] if data.text else None
        )
        item.better_example = suggested_example(
            TEMPLATES[item.pattern], item.bad_example
        )
        if not item.bad_example:
            item.expires_at = None
    return save(db, {"updated": len(matches)})


@router.delete("/patterns/{pattern_id}")
def forget_pattern(pattern_id: UUID, db: DB, profile: Profile):
    row = db.scalar(
        select(MistakePattern).filter_by(id=pattern_id, user_id=profile.user_id)
    )
    if not row:
        raise HTTPException(404, "Pattern not found.")
    db.execute(delete(Lesson).filter_by(user_id=profile.user_id, pattern=row.pattern))
    db.delete(row)
    return save(db, {"deleted": True})


def write_situation(db, data, row):
    if data.date < now().date():
        raise HTTPException(422, "Choose today or a future date.")
    fields = clean(data.model_dump())
    mapping = RULES["situations"]
    fields["pattern"] = data.pattern or mapping.get(data.type, mapping["default"])
    if fields["pattern"] not in TEMPLATES:
        raise HTTPException(422, "Unknown practice pattern.")
    for field, value in fields.items():
        setattr(row, field, value)
    db.add(row)
    db.flush()
    return save(db, row)


@router.post("/situations", status_code=201)
def add_situation(data: SituationInput, db: DB, profile: Profile):
    return write_situation(db, data, Situation(user_id=profile.user_id))


def owned_situation(db, profile, situation_id):
    row = db.scalar(
        select(Situation).filter_by(user_id=profile.user_id, id=situation_id)
    )
    if not row:
        raise HTTPException(404, "Situation not found.")
    return row


@router.put("/situations/{situation_id}")
def edit_situation(situation_id: UUID, data: SituationInput, db: DB, profile: Profile):
    row = owned_situation(db, profile, situation_id)
    db.execute(
        delete(Lesson).filter_by(
            user_id=profile.user_id, situation_id=row.id, status="new"
        )
    )
    return write_situation(db, data, row)


@router.delete("/situations/{situation_id}")
def remove_situation(situation_id: UUID, db: DB, profile: Profile):
    db.delete(owned_situation(db, profile, situation_id))
    return save(db, {"deleted": True})


@router.post("/feedback")
def feedback(data: Decision, db: DB, profile: Profile):
    uid, when = profile.user_id, now()
    event, patterns = verify(uid, data)
    items = []
    for name in patterns:
        old, key = record(db, uid, event, name, when)
        items.append(
            old
            or create_lesson(
                db,
                profile,
                when,
                key,
                "fix_it",
                name,
                event=event,
                action=data.action,
                text=data.text,
            )
        )
    _, _, scores = ranking(db, uid, when)
    transient = (
        masked(data.text)[: RULES["excerpt_length"]]
        if not profile.retention_days
        else None
    )
    return save(
        db,
        {
            "lessons": [
                present(db, profile, item, scores[item.pattern], transient=transient)
                for item in items
            ]
        },
    )


@router.get("/next-lesson")
def next_lesson(db: DB, profile: Profile):
    uid, when = profile.user_id, now()
    counts, meetings, scores = ranking(db, uid, when)
    for args in candidates(db, uid, when, counts, meetings, scores):
        create_lesson(db, profile, when, *args)
    item = choose(db, uid, when, scores)
    return save(db, present(db, profile, item, scores[item.pattern]) if item else None)


@router.post("/lessons/{lesson_id}/complete")
def submit(lesson_id: UUID, data: Completion, db: DB, profile: Profile):
    result = complete(db, profile, lesson_id, data, now())
    if result.get("passed") is False:
        item = db.get(Lesson, lesson_id)
        _, _, scores = ranking(db, profile.user_id, now())
        result["retry"] = present(db, profile, item, scores[item.pattern])
    return save(db, result)


@router.get("/summary/weekly")
def summary(db: DB, profile: Profile):
    return save(db, weekly(db, profile.user_id, now()))
