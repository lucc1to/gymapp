from django.contrib import admin
from .models import UserAchievement 

@admin.register(UserAchievement)
class UserAchievementAdmin(admin.ModelAdmin):
    list_display = ["user", "code", "unlocked_at"]