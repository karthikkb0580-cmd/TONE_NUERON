from datetime import timedelta

from fastapi import HTTPException
from sqlalchemy import func, select

from backend.app.models.coach import Lesson, MistakePattern, Progress, QuizResult

from .generation import TEMPLATES, questions
from .selection import difficulty, week_start, weekly_counts
from .settings import RULES


def complete(db, profile, lesson_id, data, when):
    uid = profile.user_id
    item = db.scalar(
        select(Lesson).filter_by(id=lesson_id, user_id=uid).with_for_update()
    )
    if not item:
        raise HTTPException(404, "Lesson not found.")
    if item.status != "new":
        raise HTTPException(409, "Lesson already closed.")
    if data.skip:
        item.status = "skipped"
        db.flush()
        return {"status": item.status, "xp_awarded": 0}
    if len(data.answers) != len(item.quiz):
        raise HTTPException(422, "Submit one answer per question.")
    score = sum(
        q["answer"] == answer for q, answer in zip(item.quiz, data.answers)
    ) / len(item.quiz)
    passed = score >= RULES["pass_score"]
    db.add(
        QuizResult(
            user_id=uid,
            lesson_id=item.id,
            score=score,
            passed=passed,
            attempted_at=when,
        )
    )
    db.flush()
    if not passed:
        item.difficulty, length = difficulty(
            item.difficulty, False, 0, profile.preferred_lesson_length
        )
        t = TEMPLATES[item.pattern]
        item.better_example = (
            t["better"] if item.better_example == t["retry"] else t["retry"]
        )
        item.quiz = questions(t, length, retry=item.better_example == t["retry"])
        db.flush()
        return {"status": "new", "passed": False, "score": score, "xp_awarded": 0}

    item.status = "done"
    progress = db.get(Progress, uid)
    today = when.date()
    if progress.last_active_date != today:
        consecutive = progress.last_active_date == today - timedelta(days=1)
        progress.streak_days = progress.streak_days + 1 if consecutive else 1
        progress.last_active_date = today
    award = RULES["xp"][item.type]
    progress.xp += award
    pattern = db.scalar(
        select(MistakePattern).filter_by(user_id=uid, pattern=item.pattern)
    )
    if pattern:
        passes = db.scalar(
            select(func.count())
            .select_from(QuizResult)
            .join(Lesson)
            .where(
                QuizResult.user_id == uid,
                QuizResult.passed.is_(True),
                Lesson.pattern == item.pattern,
            )
        )
        pattern.mastered = passes >= RULES["mastery_passes"]
    db.flush()
    return {
        "status": item.status,
        "passed": True,
        "score": score,
        "xp_awarded": award,
        "xp": progress.xp,
        "streak_days": progress.streak_days,
        "mastered": bool(pattern and pattern.mastered),
    }


def weekly(db, uid, when):
    current, previous = weekly_counts(db, uid, when)
    progress = db.get(Progress, uid)
    active = (
        progress.last_active_date
        and progress.last_active_date >= when.date() - timedelta(days=1)
    )
    rows = []
    for name in sorted(current.keys() | previous.keys()):
        count, before = current[name], previous[name]
        change = (
            "down from"
            if count < before
            else "up from"
            if count > before
            else "unchanged from"
        )
        rows.append(
            {
                "pattern": name,
                "this_week": count,
                "last_week": before,
                "summary": f"{name.replace('_', ' ')} {count} this week, {change} {before}.",
            }
        )
    return {
        "week_start": week_start(when),
        "patterns": rows,
        "xp": progress.xp,
        "streak_days": progress.streak_days if active else 0,
    }
