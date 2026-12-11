from django.urls import path
from . import views

app_name = "quiz"
urlpatterns = [
    path("", views.quiz, name="index"),
    path("api/generate/", views.api_generate, name="api_generate"),
    path("api/submit/", views.api_submit, name="api_submit"),
]

