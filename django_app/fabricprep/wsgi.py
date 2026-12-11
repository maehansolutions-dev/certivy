"""WSGI config for FabricPrep."""
import os
from django.core.wsgi import get_wsgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "fabricprep.settings")
application = get_wsgi_application()

