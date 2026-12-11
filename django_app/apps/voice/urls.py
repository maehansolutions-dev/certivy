from django.urls import path
from . import views

app_name = "voice"
urlpatterns = [
    path("", views.voice_bot, name="index"),
    path("api/stt/", views.api_stt, name="api_stt"),
    path("api/tts/", views.api_tts, name="api_tts"),
]

