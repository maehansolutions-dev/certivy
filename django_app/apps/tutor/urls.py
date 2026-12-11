from django.urls import path
from . import views

app_name = "tutor"
urlpatterns = [
    path("", views.tutor, name="index"),
    path("api/chat/", views.api_chat, name="api_chat"),
    path("api/clear/", views.api_clear_history, name="api_clear"),
]

