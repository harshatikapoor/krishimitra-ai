from django.conf import settings
from django.db import models

class Conversation(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="conversations")
    title = models.CharField(max_length=80)
    created = models.DateTimeField(auto_now_add=True)
    class Meta:
        ordering = ["-created"]

class ChatMessage(models.Model):
    conversation = models.ForeignKey(Conversation, on_delete=models.CASCADE, related_name="messages")
    role = models.CharField(max_length=5, choices=[("user", "Farmer"), ("ai", "AI")])
    text = models.TextField()
    created = models.DateTimeField(auto_now_add=True)
    class Meta:
        ordering = ["id"]
