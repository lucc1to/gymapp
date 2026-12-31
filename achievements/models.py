from django.conf import settings
from django.db import models

class UserAchievement(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="achievements")
    code = models.CharField(max_length=40)
    unlocked_at=models.DateTimeField()

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["user", "code"], name="one_achievement_per_user")
        ]

    def __str__(self):
        return f"{self.user} {self.code}"