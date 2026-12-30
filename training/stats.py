from collections import defaultdict
from datetime import timedelta

from django.db.models import DecimalField, ExpressionWrapper, F, Sum
from django.db.models.functions import TruncWeek
from django.utils import timezone

from .models import SessionSet


def done_sets(user):
    return SessionSet.objects.filter(
        session__user=user,
        session__finished_at__isnull=False,
        done=True,
    )


def personal_records(user):
    best = {}
    for s in done_sets(user).filter(reps__lte=12).select_related("exercise", "session"):
        value = s.e1rm()
        if s.exercise_id not in best or value > best[s.exercise_id]["e1rm"]:
            best[s.exercise_id] = {
                "exercise": s.exercise,
                "e1rm": value,
                "weight": s.weight_kg,
                "reps": s.reps,
                "date": s.session.started_at,
            }
    return sorted(best.values(), key=lambda r: r["exercise"].name)


def weekly_volume(user, weeks=12):  # agregacja w baize, czyli taki GROUP BY w sqlu.
    since = timezone.now() - timedelta(weeks=weeks)
    volume = ExpressionWrapper(
        F("weight_kg") * F("reps"),
        output_field=DecimalField(max_digits=12, decimal_places=1),
    )
    rows = (
        done_sets(user)
        .filter(session__started_at__gte=since)
        .annotate(week=TruncWeek("session__started_at"))
        .values("week")  # sort by week
        .annotate(total=Sum(volume))  # kazdej grupie zsumuj kg x powtorzenia
        .order_by("week")
    )
    return [
        {"week": r["week"].strftime("%d.%m"), "volume": float(r["total"])}
        for r in rows  # JS rozumie float nie decimal
    ]


def sets_per_muscle(
    user, days=7
):  # wyciskanie to 1seria na klate i 0.5 seri na barki i triceps.
    since = timezone.now() - timedelta(days=days)
    counts = defaultdict(float)
    sets = (
        done_sets(user)
        .filter(session__started_at__gte=since)
        .select_related("exercise__primary_muscle")
        .prefetch_related("exercise__secondary_muscles")
    )
    for s in sets:
        if s.exercise.primary_muscle:
            counts[s.exercise.primary_muscle.name] += 1
        for m in s.exercise.secondary_muscles.all():
            counts[m.name] += 0.5
    return sorted(counts.items(), key=lambda item: item[1], reverse=True)


def exercise_progress(user, exercise):
    best = {}
    sets = (
        done_sets(user)
        .filter(exercise=exercise, reps__lte=12)
        .select_related("session")
        .order_by("session__started_at")
    )
    for s in sets:
        day = timezone.localtime(s.session.started_at).date()
        best[day] = max(best.get(day, 0), s.e1rm())
    return [{"date": d.strftime("%d.%m"), "e1rm": float(v)} for d, v in best.items()]
