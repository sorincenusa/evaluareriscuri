"""
WSGI config for risk_evaluation project.
"""
import os
from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'risk_evaluation.settings')
application = get_wsgi_application()
