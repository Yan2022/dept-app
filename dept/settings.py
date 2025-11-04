"""
Django settings for dept project.
"""

from pathlib import Path
import os
import environ

# ---------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent.parent

# ---------------------------------------------------------------------
# Environment (.env)
# ---------------------------------------------------------------------
# Пример .env в корне проекта:
# DEBUG=False
# SECRET_KEY=change-me
# ALLOWED_HOSTS=127.0.0.1,localhost
# CSRF_TRUSTED_ORIGINS=http://127.0.0.1,http://localhost
# DB_NAME=deptdb
# DB_USER=deptuser
# DB_PASSWORD=deptpass
# DB_HOST=localhost
# DB_PORT=5432
# STATIC_URL=/static/
# WKHTMLTOPDF_CMD=C:\Program Files\wkhtmltopdf\bin\wkhtmltopdf.exe

env = environ.Env(
    DEBUG=(bool, True),
)
environ.Env.read_env(os.path.join(BASE_DIR, ".env"))
# Если есть локальный .env.local — он перезапишет/дополнит значения для локальной разработки
local_env_path = os.path.join(BASE_DIR, ".env.local")
if os.path.exists(local_env_path):
    environ.Env.read_env(local_env_path)

# ---------------------------------------------------------------------
# Core
# ---------------------------------------------------------------------
DEBUG = env("DEBUG", default=True)
SECRET_KEY = env("SECRET_KEY", default="dev-secret-key")
ALLOWED_HOSTS = env.list("ALLOWED_HOSTS", default=["127.0.0.1", "localhost"])
CSRF_TRUSTED_ORIGINS = env.list("CSRF_TRUSTED_ORIGINS", default=[])

# Путь к wkhtmltopdf (для PDF фолбэка)
WKHTMLTOPDF_CMD = env(
    "WKHTMLTOPDF_CMD",
    default=r"C:\Program Files\wkhtmltopdf\bin\wkhtmltopdf.exe",
)

# ---------------------------------------------------------------------
# Applications
# ---------------------------------------------------------------------
INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "planning",
    "monitoring",
    "portal",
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

ROOT_URLCONF = "dept.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "dept.wsgi.application"

# ---------------------------------------------------------------------
# Database
# ---------------------------------------------------------------------
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": env("DB_NAME", default="deptdb"),
        "USER": env("DB_USER", default="deptuser"),
        "PASSWORD": env("DB_PASSWORD", default="deptpass"),
        "HOST": env("DB_HOST", default="localhost"),
        "PORT": env("DB_PORT", default="5432"),
    }
}

# ---------------------------------------------------------------------
# Password validation
# ---------------------------------------------------------------------
AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

# ---------------------------------------------------------------------
# i18n / tz
# ---------------------------------------------------------------------
LANGUAGE_CODE = "ru-ru"
TIME_ZONE = "Europe/Moscow"
USE_I18N = True
USE_TZ = True

# ---------------------------------------------------------------------
# Static files
# ---------------------------------------------------------------------
STATIC_URL = env("STATIC_URL", default="/static/")
# В PROD файлы будут собираться сюда: python manage.py collectstatic
STATIC_ROOT = BASE_DIR / "staticfiles"
# Локальная папка со статикой (если есть)
STATICFILES_DIRS = [BASE_DIR / "static"] if (BASE_DIR / "static").exists() else []

# ---------------------------------------------------------------------
# Security (prod)
# ---------------------------------------------------------------------
if not DEBUG:
    # Включай HTTPS-настройки, когда за nginx/https
    SECURE_HSTS_SECONDS = 60 * 60 * 24 * 30  # 30 дней; увеличь после обкатки
    SECURE_HSTS_INCLUDE_SUBDOMAINS = False
    SECURE_HSTS_PRELOAD = False
    SECURE_SSL_REDIRECT = False  # True — если за nginx/https
    SESSION_COOKIE_SECURE = False  # True — если за https
    CSRF_COOKIE_SECURE = False     # True — если за https
    SECURE_REFERRER_POLICY = "same-origin"
    SECURE_BROWSER_XSS_FILTER = True
    SECURE_CONTENT_TYPE_NOSNIFF = True
    X_FRAME_OPTIONS = "DENY"

# ---------------------------------------------------------------------
# Defaults
# ---------------------------------------------------------------------
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
