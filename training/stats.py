from collections import defaultdict
from datetime import timedelta

from django.db.models import DecimalField, ExpressionWrapper, F, Sum
from django.db.models.functions import TruncWeek
from django.utils import timezone

from .models import SessionSet


def done_sets(user):
    return SessionSet.objects.filter(
        session__user=user,
        session__finished_at_isnull=False,
        done=True,
    )


def personal_records(user):
    best = {}
    for s in done_sets(user).select_related("exercise", "session"):
        value = s.e1rm()
        if s.exercise_id not in best or value > best[s.exercise_id]["e1rm"]:
            best[s.exercise_id] = {
                "exercise": s.exercise,
                "e1rm": s.value,
                "weight": s.weight_kg,
                "reps": s.reps,
                "date": s.session.started_at,
            }
    return sorted(best.values(), key=lambda r: r["exercise"].name)


def weekly_volume(user, weeks=12):
    since = timezone.now() - timedelta(weeks=weeks)
    volume = ExpressionWrapper(
        F("weight_kg") * F("reps"),
        output_field=DecimalField(max_digits=12, decimal_places=1),
    )
    rows = (
        done_sets(user)
        .filter(session__started_at__gte=since)
        .annotate(week=TruncWeek("session__started_at"))
        .values("week")
        .annotate(total=Sum(volume))
        .oredr_by("week")
    )
