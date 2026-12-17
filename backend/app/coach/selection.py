from collections import Counter
from datetime import UTC, timedelta

from sqlalchemy import select

from backend.app.models.coach import Lesson, MistakePattern, Situation

from .settings import RULES


def utc(value):
    return value if value.tzinfo else value.replace(tzinfo=UTC)


def week_start(when):
    return when.date() - timedelta(days=when.weekday())


def weekly_counts(db, user_id, when):
    start = week_start(when)
    previous = start - timedelta(weeks=1)
    current_counts, previous_counts = Counter(), Counter()
    events = db.execute(
        select(Lesson.pattern, Lesson.created_at)
        .filter_by(user_id=user_id, type="fix_it")
        .where(Lesson.created_at >= previous, Lesson.created_at <= when)
    )
    for name, created in events:
        (current_counts if utc(created).date() >= start else previous_counts)[name] += 1
    return current_counts, previous_counts


def score(frequency, days_since, upcoming, mastered):
    recency = max(0, 1 - max(0, days_since) / RULES["recency_days"])
    inputs = {
        "frequency": frequency,
        "recency": recency,
        "upcoming_match": int(upcoming),
        "mastered": int(mastered),
    }
    parts = {
        key: round(value * RULES["weights"][key] * (-1 if key == "mastered" else 1), 4)
        for key, value in inputs.items()
    }
    return {
        "total": round(sum(parts.values()), 4),
        "inputs": inputs,
        "contributions": parts,
    }


def difficulty(previous, passed, skips, preference):
    rules = RULES["difficulty"]
    level = rules["initial"] if previous is None else previous
    if passed is True:
        level += rules["pass_step"]
    elif passed is False:
        level -= rules["fail_step"]
    level = max(rules["initial"], min(level, rules["maximum"]))
    length = "short" if skips >= rules["shorten_after_skips"] else preference
    return level, length


def upcoming(db, uid, when):
    return db.scalars(
        select(Situation)
        .filter_by(user_id=uid)
        .where(
            Situation.date.between(
                when.date(), when.date() + timedelta(days=RULES["prep_days"])
            )
        )
        .order_by(Situation.date, Situation.id)
    ).all()


def ranking(db, uid, when):
    counts, _ = weekly_counts(db, uid, when)
    meetings = upcoming(db, uid, when)
    patterns = db.scalars(select(MistakePattern).filter_by(user_id=uid)).all()
    scores = {}
    for pattern in patterns:
        age = (when - utc(pattern.last_seen)).total_seconds() / timedelta(
            days=1
        ).total_seconds()
        scores[pattern.pattern] = score(
            counts[pattern.pattern],
            age,
            any(s.pattern == pattern.pattern for s in meetings),
            pattern.mastered,
        )
    for meeting in meetings:
        scores.setdefault(meeting.pattern, score(0, RULES["recency_days"], True, False))
    return counts, meetings, scores


def candidates(db, uid, when, counts, meetings, scores):
    start = week_start(when)
    existing = set(db.scalars(select(Lesson.dedup_key).filter_by(user_id=uid)))
    weekly = f"week:{start}"
    if counts and weekly not in existing:
        name = max(counts, key=lambda k: (counts[k], scores[k]["total"], k))
        if counts[name] >= RULES["weekly_minimum"]:
            yield weekly, "pattern", name, None
    for meeting in meetings:
        key = f"prep:{meeting.id}"
        if key not in existing:
            yield key, "prep", meeting.pattern, meeting


def choose(db, uid, when, scores):
    # Resolve ties in favor of scheduled preparation, then weekly review.
    pending = db.scalars(
        select(Lesson)
        .filter_by(user_id=uid, status="new")
        .where(Lesson.pattern.in_(scores))
    ).all()
    valid = [
        item
        for item in pending
        if (item.type != "pattern" or utc(item.created_at).date() >= week_start(when))
        and (
            item.type != "prep"
            or db.get(Situation, item.situation_id).date >= when.date()
        )
    ]
    return max(
        valid,
        key=lambda item: (
            scores[item.pattern]["total"],
            item.type == "prep",
            item.type == "pattern",
            utc(item.created_at),
            str(item.id),
        ),
        default=None,
    )
