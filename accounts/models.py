from django.conf import settings
from django.db import models

LANGUAGES = [("gu", "ગુજરાતી (Gujarati)"), ("hi", "हिन्दी (Hindi)"), ("en", "English")]
# To add a language: add it here AND in analysis/ai.py LANG_NAMES, then test it.

class Profile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="profile")
    country = models.CharField(max_length=60, default="India")
    state = models.CharField(max_length=60, blank=True)
    district = models.CharField(max_length=60, blank=True)
    village = models.CharField(max_length=80, blank=True)
    language = models.CharField(max_length=5, choices=LANGUAGES, default="en")

    def place(self):
        return ", ".join(p for p in [self.village, self.district, self.state, self.country] if p)
    def __str__(self):
        return f"Profile of {self.user.username}"
