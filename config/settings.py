"""Django settings pou pwojè MonCash + NatCash."""
import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / '.env')

SECRET_KEY = os.getenv('SECRET_KEY', 'dev-only-change-me')
DEBUG = os.getenv('DEBUG', 'True').lower() in ('1', 'true', 'yes')
ALLOWED_HOSTS = [h.strip() for h in os.getenv('ALLOWED_HOSTS', '127.0.0.1,localhost').split(',') if h.strip()]
SITE_URL = os.getenv('SITE_URL', 'http://127.0.0.1:8000')

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'payments',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'config.urls'
TEMPLATES = [{
    'BACKEND': 'django.template.backends.django.DjangoTemplates',
    'DIRS': [],
    'APP_DIRS': True,
    'OPTIONS': {'context_processors': [
        'django.template.context_processors.debug',
        'django.template.context_processors.request',
        'django.contrib.auth.context_processors.auth',
        'django.contrib.messages.context_processors.messages',
    ]},
}]
WSGI_APPLICATION = 'config.wsgi.application'

DATABASES = {'default': {'ENGINE': 'django.db.backends.sqlite3', 'NAME': BASE_DIR / 'db.sqlite3'}}

STATIC_URL = 'static/'
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'
USE_TZ = True

# ==== Peman ====
MONCASH = {
    'MODE': os.getenv('MONCASH_MODE', 'sandbox'),
    'CLIENT_ID': os.getenv('MONCASH_CLIENT_ID', ''),
    'CLIENT_SECRET': os.getenv('MONCASH_CLIENT_SECRET', ''),
}
NATCASH = {
    'MODE': os.getenv('NATCASH_MODE', 'sandbox'),
    'BASE_URL': os.getenv('NATCASH_BASE_URL', 'https://sandbox-api.natcom.ht'),
    'MERCHANT_ID': os.getenv('NATCASH_MERCHANT_ID', ''),
    'API_KEY': os.getenv('NATCASH_API_KEY', ''),
    'API_SECRET': os.getenv('NATCASH_API_SECRET', ''),
}
CSRF_TRUSTED_ORIGINS = [SITE_URL]
