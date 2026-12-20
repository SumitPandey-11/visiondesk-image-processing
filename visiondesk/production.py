"""Production settings for a single instance with persistent storage."""
import os
from pathlib import Path

from django.core.exceptions import ImproperlyConfigured

# Validate before importing development settings, which support a local secret.
if not os.environ.get('DJANGO_SECRET_KEY'):
    raise ImproperlyConfigured('DJANGO_SECRET_KEY is required in production.')

from .settings import *

DEBUG = False
ALLOWED_HOSTS = [host.strip() for host in os.environ.get('DJANGO_ALLOWED_HOSTS', '').split(',') if host.strip()]
if not ALLOWED_HOSTS:
    raise ImproperlyConfigured('DJANGO_ALLOWED_HOSTS is required.')
CSRF_TRUSTED_ORIGINS = [origin.strip() for origin in os.environ.get('DJANGO_CSRF_TRUSTED_ORIGINS', '').split(',') if origin.strip()]
DATA_DIR = Path(os.environ['VISIONDESK_DATA_DIR'])
DATABASES['default']['NAME'] = DATA_DIR / 'db.sqlite3'
DATABASES['default']['OPTIONS'] = {'timeout': 30}
MEDIA_ROOT = DATA_DIR / 'media'
MODEL_PATH = DATA_DIR / 'model_weights' / 'yolov8n.pt'
STATIC_ROOT = BASE_DIR / 'staticfiles'
MIDDLEWARE.insert(1, 'whitenoise.middleware.WhiteNoiseMiddleware')
STORAGES = {
    'default': {'BACKEND': 'django.core.files.storage.FileSystemStorage'},
    'staticfiles': {'BACKEND': 'whitenoise.storage.CompressedManifestStaticFilesStorage'},
}
INFERENCE_DEVICE = 'cpu'
# Railway terminates HTTPS and supplies the forwarded protocol header.
SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
SECURE_SSL_REDIRECT = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_HSTS_SECONDS = 3600
SECURE_CONTENT_TYPE_NOSNIFF = True
