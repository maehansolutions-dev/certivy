"""
ASGI config for FabricPrep — Django Channels + WebSocket support.
"""
import os
from django.core.asgi import get_asgi_application
from django.contrib.staticfiles.handlers import ASGIStaticFilesHandler
from channels.routing import ProtocolTypeRouter, URLRouter
from channels.security.websocket import AllowedHostsOriginValidator
import apps.tutor.routing as tutor_routing

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "fabricprep.settings")

# Wrap with ASGIStaticFilesHandler so Daphne automatically serves static files during development
django_http_app = ASGIStaticFilesHandler(get_asgi_application())

application = ProtocolTypeRouter(
    {
        "http": django_http_app,
        "websocket": AllowedHostsOriginValidator(
            URLRouter(tutor_routing.websocket_urlpatterns)
        ),
    }
)


