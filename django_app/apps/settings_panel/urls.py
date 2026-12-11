from django.urls import path
from . import views

app_name = "settings_panel"
urlpatterns = [
    path("", views.settings_view, name="index"),
    path("api/health/", views.api_health, name="api_health"),
    path("api/save-keys/", views.api_save_keys, name="api_save_keys"),
    path("api/reset/", views.api_reset, name="api_reset"),
]

