from django.db import models
from core.models import TimeStampedModel


class MuscleGroup(models.Model):
    class Region(models.TextChoices):
        CHEST = "chest", "Klatka"
        BACK = "back", "Plecy"
        SHOULDERS = "shoulders", "Barki"
        BICEPS = "biceps", "Biceps"
        TRICEPS = "triceps", "Triceps"
        LEGS = "legs", "Nogi"
        ABS = "abs", "Brzuch"

    slug = models.SlugField(unique=True)
    name = models.CharField(max_length=50)
    region = models.CharField(max_length=20, choices=Region.choices)

    class Meta:
        ordering = ["region", "name"]

    def __str__(self):
        return self.name


class Exercise(TimeStampedModel):
    class Muscle(models.TextChoices):
        CHEST = "chest", "Klatka"
        BACK = "back", "Plecy"
        SHOULDERS = "shoulders", "Barki"
        BICEPS = "biceps", "Biceps"
        TRICEPS = "triceps", "Triceps"
        LEGS = "legs", "Nogi"
        ABS = "abs", "Brzuch"

    name = models.CharField(max_length=100, unique=True)
    muscle = models.CharField(max_length=20, choices=Muscle.choices)
    description = models.TextField(blank=True)

    class Meta:
        ordering = ["muscle", "name"]

    def __str__(self):
        return self.name

    primary_muscle = models.ForeignKey(
        MuscleGroup,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="primary_exercises",
    )
    secondary_muscles = models.ManyToManyField(
        MuscleGroup,
        blank=True,
        related_name="secondary_exercises",
    )
    instructions = models.TextField(blank=True)
    image_start = models.ImageField(upload_to="exercises/", blank=True)
    image_end = models.ImageField(upload_to="exercises/", blank=True)
    source_id = models.CharField(max_length=100, blank=True)
