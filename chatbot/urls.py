from django.urls import path
from . import views
urlpatterns = [
    path("", views.chat, name="chat"),
    path("send/", views.send, name="chat_send"),
    path("<int:pk>/", views.chat, name="chat_open"),
    path("<int:pk>/delete/", views.delete, name="chat_delete"),
]
