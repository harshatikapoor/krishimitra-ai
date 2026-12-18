from django.contrib import admin
from django.urls import path, include
urlpatterns = [
    path("admin/", admin.site.urls),
    path("analysis/", include("analysis.urls")),
    path("chat/", include("chatbot.urls")),
    path("weather/", include("weather.urls")),
    path("", include("accounts.urls")),
]
