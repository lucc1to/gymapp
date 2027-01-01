from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from itertools import groupby
from typing import NamedTuple

from django.contrib import sessions
from django.utils import timezone

from achievements.rules import e1rm

from .consistency import intensity, longest_streak, week_start
from .stats import done_sets

MET_LOW, MET_HIGH = 3.5, 6.0
MAX_SESSION_HOURS = 4
MONTHS = [
    "Styczeń",
    "Luty",
    "Marzec",
    "Kwiecień",
    "Maj",
    "Czerwiec",
    "Lipiec",
    "Sierpień",
    "Wrzesień",
    "Październik",
    "Listopad",
    "Grudzień",
]
WEEKDAYS = [
    "Poniedziałek",
    "Wtorek",
    "Środa",
    "Czwartek",
    "Piątek",
    "Sobota",
    "Niedziela",
]
TILES = [
    ("workouts", "treningów"),
    ("days", "dni na siłowni"),
    ("hours", "godzin"),
    ("tonnage", "ton przerzucone"),
    ("sets", "serii"),
    ("reps", "powtórzeń"),
]


class SetData(NamedTuple):
    exercise: str
    muscles: tuple
    weight: float
    reps: int


class SessionData(NamedTuple):
    started: datetime
    hours: float
    sets: list


def muscle_shares(exercise):
    shares = []
    if exercise.primary_muscle:
        shares.append((exercise.primary_muscle.slug, exercise.primary_muscle.name, 1))
    for muscles in exercise.secondary_muscles.all():
        shares.append((muscles.slug, muscles.name, 0.5))
    return tuple(shares)


def load_sessions(user):
    sets = (
        done_sets(user)
        .select_related("session", "exercise__primary_muscle")
        .prefetch_related("exercise__secondary_muscles")
        .order_by("session__started_at", "session_id")
    )
    sessions = []
    for _, group in groupby(sets, key=lambda s: s.session_id):
        group = list(group)
        session = group[0].session
        hours = (session.finished_at - session.started_at).total_seconds() / 3600
        sessions.append(
            SessionData(
                timezone.localtime(session.started_at),
                min(max(hours, 0), MAX_SESSION_HOURS),
                [
                    SetData(
                        s.exercise.name,
                        muscle_shares(s.exercise),
                        float(s.weight_kg),
                        s.reps,
                    )
                    for s in group
                ],
            )
        )
    return sessions


def period_bounds(year, month=None):
    if month:
        next_month = date(year + month // 12, month % 12 + 1, 1)
        return date(year, month, 1), next_month - timedelta(days=1)
    return date(year, 1, 1), date(year, 12, 31)


def previous_period(year, month=None):
    if not month:
        return year - 1, None
    return (year - 1, 12) if month == 1 else (year, month - 1)


def previous_bounds(year, month, today):
    start, end = period_bounds(year, month)
    prev_start, prev_end = period_bounds(*previous_period(year, month))
    if start <= today <= end:
        prev_end = min(prev_end, prev_start + (today - start))
    return prev_start, prev_end


def between(sessions, start, end):
    return [s for s in sessions if start <= s.started.date() <= end]


def totals(sessions):
    sets = [s for session in sessions for s in session.sets]
    return {
        "workouts": len(sessions),
        "days": len({session.started.date() for session in sessions}),
        "hours": sum(session.hours for session in sessions),
        "tonnage": sum(s.weight * s.reps for s in sets) / 1000,
        "sets": len(sets),
        "reps": sum(s.reps for s in sets),
    }


def records(sessions, start, end):
    best = {}
    improved = {}
    count = 0
    for session in sessions:
        day = session.started.date()
        if day > end:
            break
        session_best = {}
        for s in session.sets:
            if 1 <= s.reps <= 12:
                session_best[s.exercise] = max(
                    session_best.get(s.exercise, 0), e1rm(s.weight, s.reps)
                )
        for exercise, value in session_best.items():
            old = best.get(exercise)
            if day >= start and old is not None and value > old:
                count += 1
                first_old = improved.get(exercise, (old, value))[0]
                improved[exercise] = (first_old, value)
            best[exercise] = max(old or 0, value)
    rows = [
        {"exercise": name, "old": old, "new": new, "gain": new - old}
        for name, (old, new) in improved.items()
    ]
    return count, sorted(rows, key=lambda r: r["gain"], reverse=True)[:5]


def chart_data(sessions, month):
    volume = defaultdict(float)
    for session in sessions:
        key = session.started.day if month else session.started.month
        volume[key] += sum(s.weight * s.reps for s in session.sets) / 1000
    if month:
        return [
            {"label": str(day), "value": round(v, 2)}
            for day, v in sorted(volume.items())
        ]
    return [
        {"label": name[:3], "value": round(volume[i], 2)}
        for i, name in enumerate(MONTHS, start=1)
    ]


def summarize(sessions, year, month, weekly_target, body_weight, today):
    start, end = period_bounds(year, month)
    inside = between(sessions, start, end)
    current = totals(inside)
    previous = totals(between(sessions, *previous_bounds(year, month, today)))

    tiles = [
        {
            "label": label,
            "value": current[key],
            "delta": round((current[key] - previous[key]) / previous[key] * 100)
            if previous[key]
            else None,
        }
        for key, label in TILES
    ]

    exercises = Counter(s.exercise for session in inside for s in session.sets)
    muscles = defaultdict(float)
    names = {}
    for session in inside:
        for s in session.sets:
            for slug, name, share in s.muscles:
                muscles[slug] += share
                names[slug] = name
    top = max(muscles.values(), default=0)

    weekdays = Counter(session.started.weekday() for session in inside)
    hours = Counter(session.started.hour for session in inside)
    days = {session.started.date() for session in sessions}
    pr_count, pr_rows = records(sessions, start, end)

    return {
        "workouts": current["workouts"],
        "tiles": tiles,
        "top_exercises": exercises.most_common(5),
        "muscles": [
            (names[slug], v)
            for slug, v in sorted(muscles.items(), key=lambda i: i[1], reverse=True)
        ],
        "muscle_levels": {slug: intensity(v, top) for slug, v in muscles.items()},
        "pr_count": pr_count,
        "records": pr_rows,
        "streak": longest_streak(
            {d for d in days if start <= week_start(d) <= end}, weekly_target
        ),
        "weekday": WEEKDAYS[weekdays.most_common(1)[0][0]] if weekdays else None,
        "hour": hours.most_common(1)[0][0] if hours else None,
        "kcal": (
            (
                round(MET_LOW * body_weight * current["hours"], -1),
                round(MET_HIGH * body_weight * current["hours"], -1),
            )
            if body_weight
            else None
        ),
        "chart": chart_data(inside, month),
    }
