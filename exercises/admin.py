from django.contrib import admin
from exercises.models import MuscleGroup
from .models import Exercise


@admin.register(Exercise)  # git
class ExerciseAdmin(admin.ModelAdmin):
    list_display = ["name", "muscle"]
    list_filter = ["muscle"]
    search_fields = ["name"]
    filter_horizontal = ["secondary_muscles"]


@admin.register(MuscleGroup)
class MuscleGroupAdmin(admin.ModelsAdmin):
    list_display = ["name", "slug", "region"]
    list_filter = ["region"]
