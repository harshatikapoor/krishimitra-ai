from django.conf import settings
from django.db import models

class ImageAnalysis(models.Model):
    CATEGORIES = [("soil", "Soil"), ("crop", "Crop / Leaf"), ("environment", "Farm environment")]
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="analyses")
    category = models.CharField(max_length=12, choices=CATEGORIES)
    crop_type = models.CharField(max_length=60, blank=True)
    crop_age = models.CharField(max_length=40, blank=True)
    description = models.TextField(max_length=600, blank=True)
    language = models.CharField(max_length=5, default="en")
    result = models.JSONField(null=True, blank=True)   # structured Gemini output (in `language`)
    error = models.TextField(blank=True)               # set if the AI call failed
    created = models.DateTimeField(auto_now_add=True)
    class Meta:
        ordering = ["-created"]
    def __str__(self):
        return f"{self.get_category_display()} analysis #{self.pk}"

class AnalysisImage(models.Model):
    analysis = models.ForeignKey(ImageAnalysis, on_delete=models.CASCADE, related_name="images")
    file = models.ImageField(upload_to="uploads/%Y/%m/")
