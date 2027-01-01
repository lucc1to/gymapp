from itertools import groupby
from django.db import transaction
from django.utils import timezone
from accounts.models import Profile
from training.stats import done_sets
from .models import UserAchievement
from .rules import ACHIEVEMENTS, SetData, evaluate

def load_sessions(user):
    sets = (
        done_sets(user).select_related("session", "exercise__primary_muscle").order_by("session__started_at", "session_id")
    )
    for _, group in groupby(sets, key=lambda s: s.session_id):
        group = list(group)
        yield timezone.localtime(group[0].session.started_at), [
            SetData(
                s.exercise.name,
                s.exercise.primary_muscle.region if s.exercise.primary_muscle else "",
                float(s.weight_kg),
                s.reps,
            )
            for s in group
        ]

@transaction.atomic
def sync(user):
    profile, _ = Profile.objects.get_or_create(user=user)
    unlocked, state = evaluate(load_sessions(user), profile.weekly_target)
    user.achievements.exclude(code__in=unlocked).delete()
    new_codes = set()
    for code, when in unlocked.items():
        _, created = UserAchievement.objects.update_or_create(user=user, code=code, defaults={"unlocked_at": when})
        if created:
            new_codes.add(code)
    return [a for a in ACHIEVEMENTS if a.code in new_codes], unlocked, state