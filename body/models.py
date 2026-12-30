from django.conf import settings
from django.db import models
from django.utils import timezone

from core.models import TimeStampedModel

class BodyMeasurement(TimeStampedModel):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="measurements")
    date = models.DateField(default=timezone.localdate)
    weight_kg = models.DecimalField(max_digits=5, decimal_places=1)
    body_fat_pct = models.DecimalField(max_digits=4, decimal_places=1, null=True, blank=True)

    class Meta:
        ordering = ["date"]
        constraints = [
            models.UniqueConstraint(fields=["user", "date"], name="unique_measurement_per_day")
        ]

    def __str__(self):
        return f"{self.user} {self.date}: {self.weight_kg} kg"

class DailyIntake(TimeStampedModel):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="intakes")
    date = models.DateField(default=timezone.localdate)
    kcal = models.PositiveIntegerField()
    protein_g = models.PositiveSmallIntegerField(null=True, blank=True)

    class Meta:
        ordering = ["date"]
        constraints = [
            models.UniqueConstraint(fields=["user", "date"], name="one_intake_per_day"),
        ]

    def __str__(self):
        return f"{self.user} {self.date}: {self.kcal} kcal"