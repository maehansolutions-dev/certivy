"""
FabricPrep — Main URL Configuration
"""
from django.urls import path, include
from django.views.generic import RedirectView
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    # Redirect root to dashboard
    path("", RedirectView.as_view(url="/dashboard/", permanent=False)),

    # App routes
    path("dashboard/", include("apps.dashboard.urls")),
    path("tutor/", include("apps.tutor.urls")),
    path("voice/", include("apps.voice.urls")),
    path("journal/", include("apps.journal.urls")),
    path("quiz/", include("apps.quiz.urls")),
    path("analytics/", include("apps.analytics.urls")),
    path("settings/", include("apps.settings_panel.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATICFILES_DIRS[0])


