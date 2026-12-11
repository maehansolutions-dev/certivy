from django.urls import path
from . import views

app_name = "analytics"
urlpatterns = [
    path("", views.analytics, name="index"),
    path("api/data/", views.api_data, name="api_data"),
]

