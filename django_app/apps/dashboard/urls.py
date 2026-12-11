from django.urls import path
from . import views
from . import study_plan_views

app_name = "dashboard"
urlpatterns = [
    path("", views.dashboard, name="index"),
    path("study-plan/", study_plan_views.study_plan, name="study_plan"),
    path("api/progress/", study_plan_views.api_update_progress, name="api_progress"),
]
