from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models

from core.models import TimeStampedModel


# Create your models here.
class Profile(TimeStampedModel):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="profile"
    )  # jeden uzytkownik ma dokladnie 1 profil
    height_cm = models.PositiveSmallIntegerField(null=True, blank=True)
    default_rest_seconds = models.PositiveSmallIntegerField(default=90)
    weekly_target = models.PositiveSmallIntegerField(
        default=3, validators=[MinValueValidator(1), MaxValueValidator(7)]
    )
    training_days = models.CharField(max_length=7, blank=True)

    def planned_weekdays(self):
        return {int(d) for d in self.training_days}

    def __str__(self):
        return self.user.username
