from django.urls import path
from . import views

app_name = "journal"
urlpatterns = [
    path("", views.journal, name="index"),
    path("api/entries/", views.api_entries, name="api_entries"),
    path("api/save/", views.api_save, name="api_save"),
    path("api/delete/<int:entry_id>/", views.api_delete, name="api_delete"),
    path("api/summarize/", views.api_summarize, name="api_summarize"),
]

