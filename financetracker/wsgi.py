import os
from webbrowser import get
from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'financetracker.settings')
application = get_wsgi_application()
