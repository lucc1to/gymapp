from django.contrib import admin
from exercises.models import MuscleGroup
from .models import Exercise


@admin.register(Exercise)  # git
class ExerciseAdmin(admin.ModelAdmin):
    list_display = ["name", "primary_muscle"]
    list_filter = ["primary_muscle__region"]
    search_fields = ["name"]
    filter_horizontal = ["secondary_muscles"]


@admin.register(MuscleGroup)
class MuscleGroupAdmin(admin.ModelAdmin):
    list_display = ["name", "slug", "region"]
    list_filter = ["region"]
