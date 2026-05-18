"""
WSGI config for risk_evaluation project.
"""

import os
import sys

path = '/home/sorincenusa/risk_evaluation'
if path not in sys.path:
    sys.path.append(path)

os.environ['DJANGO_SETTINGS_MODULE'] = 'risk_evaluation.settings'

from django.core.wsgi import get_wsgi_application
application = get_wsgi_application()
