from django.urls import path
from . import views
urlpatterns = [
    path("new/", views.analyze, name="analyze"),
    path("history/", views.history, name="history"),
    path("<int:pk>/", views.result, name="analysis_result"),
    path("<int:pk>/retry/", views.retry, name="analysis_retry"),
    path("<int:pk>/delete/", views.delete, name="analysis_delete"),
    path("image/<int:pk>/", views.image, name="analysis_image"),
]
