from collections import defaultdict
from datetime import timedelta

from django.utils import timezone

from .stats import done_sets

def week_start(day):
    return day - timedelta(days=day.weekday())

def daily_volume(user):
    volume = defaultdict(float)
    for s in done_sets(user).select_related("session"):
        day = timezone.localtime(s.session.started_at).date()
        volume[day] += float(s.weight_kg * s.reps)
    return volume

def workout_days(user):
    return {
        timezone.localtime(started).date()
        for started in user.sessions.filter(finished_at__isnull=False, sets__done=True).values_list("started_at", flat=True)    }

def weekly_counts(days):
    counts = defaultdict(int)
    for day in days:
        counts[week_start(day)] += 1
    return counts

def current_streak(days, target, today):
    counts = weekly_counts(days)
    week = week_start(today)
    if counts[week] < target:
        week -= timedelta(days=7)
    streak = 0
    while counts[week] >= target:
        streak += 1
        week -= timedelta(days=7)
    return streak

def longest_streak(days, target):
    counts = weekly_counts(days)
    if not counts:
        return 0
    week, last = min(counts), max(counts)
    best = run = 0
    while week <= last:
        run = run + 1 if counts[week] >= target else 0
        best = max(best, run)
        week += timedelta(weeks=1)
    return best

def intensity(value,top):
    if value <= 0:
        return 1
    return min(4, 1 + int(3 * value / top)) if top else 1

def heatmap(days, volume, planned_weekdays, today, weeks=53):
    start = week_start(today) - timedelta(weeks=weeks-1)
    top = max(volume.values(), default=0)
    first = min(days, default=today)
    columns = []
    for w in range(weeks):
        column = []
        for d in range(7):
            day = start + timedelta(weeks=w, days=d)
            if day > today:
                state, level = "future", 0
            elif day in days:
                state, level = "done", intensity(volume.get(day, 0), top)
            elif first and day > first and day.weekday() in planned_weekdays:
                state, level = "missed", 0
            else:
                state, level = "rest", 0
            column.append({"date":day, "state": state, "level": level})
        columns.append(column)
    return columns