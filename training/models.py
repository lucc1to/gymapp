from decimal import Decimal
from django.conf import settings
from django.db import models
from django.utils import timezone
from core.models import TimeStampedModel
from exercises.models import Exercise
from datetime import timedelta


class Workout(TimeStampedModel):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="workouts",
    )
    name = models.CharField(max_length=100)
    notes = models.TextField(blank=True)

    def __str__(self):
        return self.name

    def total_volume(self):
        return sum(item.volume() for item in self.items.all())

    def exercises_label(self):
        n = self.items.count()
        if n == 1:
            return "1 ćwiczenie"
        if n % 10 in [2, 3, 4] and n % 100 not in [12, 13, 14]:
            return f"{n} ćwiczenia"
        return f"{n} ćwiczeń"

    def start_session(self):
        session = WorkoutSession.objects.create(
            user=self.user,
            workout=self,
            name=self.name,
        )
        for item in self.items.all():
            for number in range(1, item.sets + 1):
                SessionSet.objects.create(
                    session=session,
                    exercise=item.exercise,
                    order=item.order,
                    set_number=number,
                    weight_kg=item.weight_kg,
                    reps=item.reps,
                    rir=item.rir,
                    rest_seconds=item.rest_seconds,
                )
        return session


class WorkoutExercise(TimeStampedModel):
    workout = models.ForeignKey(
        Workout,
        on_delete=models.CASCADE,
        related_name="items",
    )
    exercise = models.ForeignKey(
        Exercise, on_delete=models.PROTECT
    )  # jedno cwiczenie moze byc w wielu planach
    order = models.PositiveSmallIntegerField(default=0)
    sets = models.PositiveSmallIntegerField(default=3)
    reps = models.PositiveSmallIntegerField()
    weight_kg = models.DecimalField(max_digits=5, decimal_places=1)
    rest_seconds = models.PositiveSmallIntegerField(default=90)
    rir = models.PositiveSmallIntegerField(null=True, blank=True)
    notes = models.CharField(max_length=200, blank=True)

    class Meta:
        ordering = ["order"]

    def __str__(self):
        return f"{self.exercise} {self.sets}x{self.reps}"

    def volume(self):
        return self.sets * self.reps * self.weight_kg

    def rest_display(self):
        minutes = self.rest_seconds // 60
        seconds = self.rest_seconds % 60
        return f"{minutes}:{seconds:02d}"

    def move(self, direction):
        items = list(self.workout.items.all())
        i = items.index(self)
        j = i + direction
        if 0 <= j < len(items):
            items[i], items[j] = items[j], items[i]
            for position, item in enumerate(items, start=1):
                item.order = position
                item.save(update_fields=["order"])


class WorkoutSession(TimeStampedModel):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="sessions",
    )
    workout = models.ForeignKey(
        Workout,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="sessions",
    )
    name = models.CharField(max_length=100)
    started_at = models.DateTimeField(default=timezone.now)
    finished_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.name} {self.started_at:%d.%m.%Y}"

    def is_active(self):
        return self.finished_at is None

    def total_volume(self):
        return sum(s.volume() for s in self.sets.filter(done=True))

    def finish(self):
        self.finished_at = timezone.now()
        self.save()

    def duration(self):
        end = self.finished_at or timezone.now()
        return end - self.started_at

    def duration_display(self):
        duration = self.duration()
        total_seconds = int(duration.total_seconds())
        hours, remainder = divmod(total_seconds, 3600)
        minutes, seconds = divmod(remainder, 60)
        if hours > 0:
            return f"{hours}:{minutes:02d}:{seconds:02d}"
        else:
            return f"{minutes}:{seconds:02d}"

    def rest_ends_at(self):
        last = self.sets.filter(done_at__isnull=False).order_by("-done_at").first()
        if last is None:
            return None
        return last.done_at + timedelta(seconds=last.rest_seconds)


class SessionSet(TimeStampedModel):
    session = models.ForeignKey(
        WorkoutSession,
        on_delete=models.CASCADE,
        related_name="sets",
    )
    exercise = models.ForeignKey(Exercise, on_delete=models.PROTECT)
    order = models.PositiveSmallIntegerField(default=0)
    set_number = models.PositiveSmallIntegerField()
    weight_kg = models.DecimalField(max_digits=5, decimal_places=1)
    reps = models.PositiveSmallIntegerField()
    rir = models.PositiveSmallIntegerField(null=True, blank=True)
    done = models.BooleanField(default=False)
    rest_seconds = models.PositiveSmallIntegerField(default=90)
    done_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["order", "set_number"]

    def __str__(self):
        return f"{self.exercise} seria {self.set_number}"

    def volume(self):
        return self.weight_kg * self.reps

    def previous(self):
        return (
            SessionSet.objects.filter(
                session__user=self.session.user,
                session__finished_at__isnull=False,
                session__started_at__lt=self.session.started_at,
                exercise=self.exercise,
                set_number=self.set_number,
                done=True,
            )
            .order_by("-session__started_at")
            .first()
        )

    def e1rm(self):
        if self.reps <= 1:
            return self.weight_kg
        return round(self.weight_kg * (1 + Decimal(self.reps) / 30), 1)

    def is_pr(self):
        if not self.done or self.reps > 12:
            return False
        previous = SessionSet.objects.filter(
            session__user=self.session.user,
            session__started_at__lt=self.session.started_at,
            exercise=self.exercise,
            done=True,
            reps__lte=12
        )
        best = max((s.e1rm() for s in previous), default=None)
        return best is not None and self.e1rm() > best
