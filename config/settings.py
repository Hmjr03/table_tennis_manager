import os
from pathlib import Path

import dj_database_url
from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parent.parent


# =====================================================
# ENVIRONMENT
# =====================================================

load_dotenv(BASE_DIR / ".env")


def env_bool(name, default=False):
    value = os.getenv(
        name,
        str(default),
    )

    return value.strip().lower() in {
        "1",
        "true",
        "yes",
        "on",
    }


DEBUG = env_bool(
    "DJANGO_DEBUG",
    True,
)


SECRET_KEY = os.getenv(
    "DJANGO_SECRET_KEY",
)

if not SECRET_KEY:
    if DEBUG:
        SECRET_KEY = (
            "django-insecure-local-development-only-"
            "table-tennis-manager"
        )
    else:
        raise RuntimeError(
            "DJANGO_SECRET_KEY must be configured "
            "when DEBUG is False."
        )


default_hosts = "localhost,127.0.0.1"

ALLOWED_HOSTS = [
    host.strip()
    for host in os.getenv(
        "DJANGO_ALLOWED_HOSTS",
        default_hosts,
    ).split(",")
    if host.strip()
]

RENDER_EXTERNAL_HOSTNAME = os.getenv(
    "RENDER_EXTERNAL_HOSTNAME",
    "",
).strip()

if (
    RENDER_EXTERNAL_HOSTNAME
    and RENDER_EXTERNAL_HOSTNAME not in ALLOWED_HOSTS
):
    ALLOWED_HOSTS.append(RENDER_EXTERNAL_HOSTNAME)


CSRF_TRUSTED_ORIGINS = [
    origin.strip()
    for origin in os.getenv(
        "DJANGO_CSRF_TRUSTED_ORIGINS",
        "",
    ).split(",")
    if origin.strip()
]

if RENDER_EXTERNAL_HOSTNAME:
    render_origin = f"https://{RENDER_EXTERNAL_HOSTNAME}"
    if render_origin not in CSRF_TRUSTED_ORIGINS:
        CSRF_TRUSTED_ORIGINS.append(render_origin)


# =====================================================
# APPLICATIONS
# =====================================================

INSTALLED_APPS = [
    "anymail",
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "accounts",
    "players",
    "matches",
    "performance",
    "dashboard",
    "planning",
    "finances",
    "notes",
    "competitions",
    "legal",
    "subscriptions.apps.SubscriptionsConfig",
]


# =====================================================
# MIDDLEWARE
# =====================================================

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.locale.LocaleMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "subscriptions.middleware.SubscriptionAccessMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]


# =====================================================
# URL / TEMPLATE CONFIGURATION
# =====================================================

ROOT_URLCONF = "config.urls"


TEMPLATES = [
    {
        "BACKEND": (
            "django.template.backends.django."
            "DjangoTemplates"
        ),
        "DIRS": [
            BASE_DIR / "templates",
        ],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                (
                    "django.template.context_processors."
                    "request"
                ),
                (
                    "django.contrib.auth.context_processors."
                    "auth"
                ),
                (
                    "django.contrib.messages.context_processors."
                    "messages"
                ),
                "subscriptions.context_processors.subscription_access",
                "config.public.public_metadata",
            ],
        },
    },
]


WSGI_APPLICATION = "config.wsgi.application"


# =====================================================
# DATABASE
# =====================================================

DATABASE_URL = os.getenv(
    "DATABASE_URL",
)


if DATABASE_URL:
    DATABASES = {
        "default": dj_database_url.parse(
            DATABASE_URL,
            conn_max_age=600,
            conn_health_checks=True,
            ssl_require=not DEBUG,
        )
    }
else:
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": BASE_DIR / "db.sqlite3",
        }
    }


# =====================================================
# AUTHENTICATION
# =====================================================

AUTH_USER_MODEL = "accounts.User"


AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": (
            "django.contrib.auth.password_validation."
            "UserAttributeSimilarityValidator"
        ),
    },
    {
        "NAME": (
            "django.contrib.auth.password_validation."
            "MinimumLengthValidator"
        ),
    },
    {
        "NAME": (
            "django.contrib.auth.password_validation."
            "CommonPasswordValidator"
        ),
    },
    {
        "NAME": (
            "django.contrib.auth.password_validation."
            "NumericPasswordValidator"
        ),
    },
]


LOGIN_URL = "/accounts/login/"
LOGIN_REDIRECT_URL = "dashboard:home"
LOGOUT_REDIRECT_URL = "accounts:login"


# =====================================================
# INTERNATIONALIZATION
# =====================================================

LANGUAGE_CODE = os.getenv(
    "DJANGO_LANGUAGE_CODE",
    "en-us",
)

LANGUAGES = [
    ("en", "English"),
    ("pt-br", "Português"),
    ("es", "Español"),
]

LOCALE_PATHS = [BASE_DIR / "locale"]


TIME_ZONE = os.getenv(
    "DJANGO_TIME_ZONE",
    "UTC",
)


USE_I18N = True
USE_TZ = True


# =====================================================
# LEGAL DOCUMENTS
# =====================================================

LEGAL_DOCUMENTS_VERSION = os.getenv(
    "LEGAL_DOCUMENTS_VERSION",
    "2026-09-08",
)
LEGAL_EFFECTIVE_DATE = os.getenv(
    "LEGAL_EFFECTIVE_DATE",
    "2026-09-08",
)
LEGAL_CONTROLLER_NAME = os.getenv(
    "LEGAL_CONTROLLER_NAME",
    "Escola de Tênis de Mesa",
)
LEGAL_CONTACT_EMAIL = os.getenv(
    "LEGAL_CONTACT_EMAIL",
    "contato@escoladetenisdemesa.com.br",
)
LEGAL_COUNTRY = os.getenv(
    "LEGAL_COUNTRY",
    "Brazil",
)


# =====================================================
# OPERATIONAL RESILIENCE
# =====================================================

BACKUP_ROOT = Path(
    os.getenv("DJANGO_BACKUP_ROOT", BASE_DIR / "backups")
)
PG_DUMP_BINARY = os.getenv(
    "DJANGO_PG_DUMP_BINARY",
    "pg_dump",
)
PG_RESTORE_BINARY = os.getenv(
    "DJANGO_PG_RESTORE_BINARY",
    "pg_restore",
)


# =====================================================
# STATIC FILES
# =====================================================

STATIC_URL = "/static/"


STATICFILES_DIRS = [
    BASE_DIR / "static",
]


STATIC_ROOT = BASE_DIR / "staticfiles"


STORAGES = {
    "default": {
        "BACKEND": (
            "django.core.files.storage."
            "FileSystemStorage"
        ),
    },
    "staticfiles": {
        "BACKEND": (
            "django.contrib.staticfiles.storage.StaticFilesStorage"
            if DEBUG
            else "whitenoise.storage.CompressedManifestStaticFilesStorage"
        ),
    },
}


# =====================================================
# MEDIA FILES
# =====================================================

MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"


# =====================================================
# EMAIL
# =====================================================

EMAIL_BACKEND = os.getenv(
    "DJANGO_EMAIL_BACKEND",
    "django.core.mail.backends.console.EmailBackend",
)


DEFAULT_FROM_EMAIL = os.getenv(
    "DJANGO_DEFAULT_FROM_EMAIL",
    "ETM Manager <noreply@localhost>",
)

EMAIL_HOST = os.getenv("DJANGO_EMAIL_HOST", "")
EMAIL_PORT = int(os.getenv("DJANGO_EMAIL_PORT", "587"))
EMAIL_HOST_USER = os.getenv("DJANGO_EMAIL_HOST_USER", "")
EMAIL_HOST_PASSWORD = os.getenv(
    "DJANGO_EMAIL_HOST_PASSWORD",
    "",
)
EMAIL_USE_TLS = env_bool("DJANGO_EMAIL_USE_TLS", True)
EMAIL_TIMEOUT = int(os.getenv("DJANGO_EMAIL_TIMEOUT", "10"))

ANYMAIL = {
    "RESEND_API_KEY": os.getenv("RESEND_API_KEY", ""),
}

PASSWORD_RESET_TIMEOUT = int(
    os.getenv("DJANGO_PASSWORD_RESET_TIMEOUT", "3600")
)


# =====================================================
# BILLING
# =====================================================

# Billing is deliberately opt-in. Deploying this code cannot create charges
# until the flag and all provider credentials are configured explicitly.
# Free access takes precedence over legacy billing environment variables.
FREE_ACCESS = True
STRIPE_BILLING_ENABLED = env_bool("STRIPE_BILLING_ENABLED", False)
STRIPE_LIVE_MODE = env_bool("STRIPE_LIVE_MODE", False)
STRIPE_PUBLISHABLE_KEY = os.getenv("STRIPE_PUBLISHABLE_KEY", "").strip()
STRIPE_SECRET_KEY = os.getenv("STRIPE_SECRET_KEY", "").strip()
STRIPE_WEBHOOK_SECRET = os.getenv("STRIPE_WEBHOOK_SECRET", "").strip()
STRIPE_PRICE_STARTER_MONTHLY = os.getenv(
    "STRIPE_PRICE_STARTER_MONTHLY", ""
).strip()
STRIPE_PRICE_STARTER_YEARLY = os.getenv(
    "STRIPE_PRICE_STARTER_YEARLY", ""
).strip()
STRIPE_PRICE_PROFESSIONAL_MONTHLY = os.getenv(
    "STRIPE_PRICE_PROFESSIONAL_MONTHLY", ""
).strip()
STRIPE_PRICE_PROFESSIONAL_YEARLY = os.getenv(
    "STRIPE_PRICE_PROFESSIONAL_YEARLY", ""
).strip()
STRIPE_PRICE_ORGANIZATION_MONTHLY = os.getenv(
    "STRIPE_PRICE_ORGANIZATION_MONTHLY", ""
).strip()
STRIPE_PRICE_ORGANIZATION_YEARLY = os.getenv(
    "STRIPE_PRICE_ORGANIZATION_YEARLY", ""
).strip()

# Trial rollout is separate from billing so existing users can never be
# locked out by an incomplete payment configuration.
SUBSCRIPTION_TRIAL_ENABLED = env_bool("SUBSCRIPTION_TRIAL_ENABLED", False)
SUBSCRIPTION_TRIAL_DAYS = int(os.getenv("SUBSCRIPTION_TRIAL_DAYS", "30"))
SUBSCRIPTION_ACCESS_ENFORCED = env_bool(
    "SUBSCRIPTION_ACCESS_ENFORCED", False
)


# =====================================================
# LOGGING
# =====================================================

LOG_LEVEL = os.getenv(
    "DJANGO_LOG_LEVEL",
    "INFO",
).upper()

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "standard": {
            "format": (
                "{asctime} {levelname} "
                "{name}: {message}"
            ),
            "style": "{",
        },
    },
    "handlers": {
        "console": {
            "class": "logging.StreamHandler",
            "formatter": "standard",
        },
    },
    "root": {
        "handlers": ["console"],
        "level": LOG_LEVEL,
    },
    "loggers": {
        "django.request": {
            "handlers": ["console"],
            "level": "ERROR",
            "propagate": False,
        },
        "django.security": {
            "handlers": ["console"],
            "level": "WARNING",
            "propagate": False,
        },
    },
}


# =====================================================
# SECURITY
# =====================================================

SESSION_COOKIE_HTTPONLY = True

CSRF_COOKIE_HTTPONLY = True

X_FRAME_OPTIONS = "DENY"

SECURE_CONTENT_TYPE_NOSNIFF = True


if not DEBUG:
    SECURE_SSL_REDIRECT = True

    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True

    SECURE_HSTS_SECONDS = int(
        os.getenv(
            "DJANGO_SECURE_HSTS_SECONDS",
            "3600",
        )
    )

    SECURE_HSTS_INCLUDE_SUBDOMAINS = env_bool(
        "DJANGO_SECURE_HSTS_INCLUDE_SUBDOMAINS",
        False,
    )

    SECURE_HSTS_PRELOAD = env_bool(
        "DJANGO_SECURE_HSTS_PRELOAD",
        False,
    )

    SECURE_PROXY_SSL_HEADER = (
        "HTTP_X_FORWARDED_PROTO",
        "https",
    )
