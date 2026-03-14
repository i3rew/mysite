"""
Django settings for mysite project.
"""

import os
from pathlib import Path
from urllib.parse import urlparse

from django.core.exceptions import ImproperlyConfigured
from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


def get_env(name, default=None, required=False):
    value = os.getenv(name, default)
    if required and (value is None or str(value).strip() == ""):
        raise ImproperlyConfigured(f"Set the {name} environment variable.")
    return value


def get_bool_env(name, default=False):
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "t", "yes", "y", "on"}


def get_list_env(name, default=None):
    value = os.getenv(name)
    if value is None or not value.strip():
        return list(default or [])
    return [item.strip() for item in value.split(",") if item.strip()]


def get_path_env(name, default):
    value = Path(os.getenv(name, default)).expanduser()
    if not value.is_absolute():
        value = BASE_DIR / value
    return value


def normalize_host(value):
    if "://" in value:
        parsed = urlparse(value)
        if parsed.hostname:
            return parsed.hostname
    return value


SECRET_KEY = get_env("DJANGO_SECRET_KEY", required=True)
SCAN_TOKEN = get_env("SCAN_TOKEN", required=True)
DEBUG = get_bool_env("DJANGO_DEBUG", False)
PUBLIC_BASE_URL = get_env("PUBLIC_BASE_URL", "http://127.0.0.1:8000").rstrip("/")
TRUST_PROXY_HEADERS = get_bool_env("TRUST_PROXY_HEADERS", False)
EXPORT_SCANS_ON_SAVE = get_bool_env("EXPORT_SCANS_ON_SAVE", False)

public_url = urlparse(PUBLIC_BASE_URL)
default_allowed_hosts = ["127.0.0.1", "localhost"]
if public_url.hostname and public_url.hostname not in default_allowed_hosts:
    default_allowed_hosts.append(public_url.hostname)

ALLOWED_HOSTS = [
    normalize_host(host)
    for host in get_list_env("DJANGO_ALLOWED_HOSTS", default_allowed_hosts)
]
if DEBUG and "0.0.0.0" not in ALLOWED_HOSTS:
    ALLOWED_HOSTS.append("0.0.0.0")

default_csrf_trusted_origins = []
if public_url.scheme in {"http", "https"} and public_url.hostname not in {"127.0.0.1", "localhost"}:
    default_csrf_trusted_origins.append(PUBLIC_BASE_URL)
CSRF_TRUSTED_ORIGINS = get_list_env(
    "DJANGO_CSRF_TRUSTED_ORIGINS",
    default_csrf_trusted_origins,
)

GEOIP_PATH = str(get_path_env("GEOIP_PATH", "geoip"))
EXPORT_ROOT = get_path_env("EXPORT_ROOT", "runtime/exports")
SCANS_CSV_PATH = EXPORT_ROOT / "scans.csv"
SCANS_MAP_PATH = EXPORT_ROOT / "scans_map.html"

SECURE_SSL_REDIRECT = get_bool_env("DJANGO_SECURE_SSL_REDIRECT", not DEBUG)
SESSION_COOKIE_SECURE = get_bool_env("DJANGO_SESSION_COOKIE_SECURE", not DEBUG)
CSRF_COOKIE_SECURE = get_bool_env("DJANGO_CSRF_COOKIE_SECURE", not DEBUG)
SESSION_COOKIE_SAMESITE = "Lax"
CSRF_COOKIE_SAMESITE = "Lax"
SECURE_REFERRER_POLICY = "strict-origin-when-cross-origin"
SECURE_CONTENT_TYPE_NOSNIFF = True

if TRUST_PROXY_HEADERS:
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")


INSTALLED_APPS = [
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "tracking.apps.TrackingConfig",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "mysite.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "mysite.wsgi.application"


DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": get_path_env("SQLITE_PATH", "db.sqlite3"),
    }
}


AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.CommonPasswordValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.NumericPasswordValidator",
    },
]


LANGUAGE_CODE = "en-us"
TIME_ZONE = get_env("DJANGO_TIME_ZONE", "America/Chicago")
USE_I18N = True
USE_TZ = True


STATIC_URL = "/static/"
STATIC_ROOT = get_path_env("STATIC_ROOT", "staticfiles")


DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
