from django.contrib import admin

from .models import BodyMeasurement, DailyIntake

@admin.register(BodyMeasurement)
class BodyMeasurementAdmin(admin.ModelAdmin):
    list_display = ["user", "date", "weight_kg", "body_fat_pct"]
    list_filter = ["user"]

@admin.register(DailyIntake)
class DailyIntakeAdmin(admin.ModelAdmin):
    list_display = ["user", "date", "kcal", "protein_g"]
    list_filter = ["user"]