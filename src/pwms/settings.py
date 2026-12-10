"""
Django settings for pwms project.

For more information on this file, see
https://docs.djangoproject.com/en/6.1/topics/settings/

For the full list of settings and their values, see
https://docs.djangoproject.com/en/6.1/ref/settings/
"""

from pathlib import Path

import ldap
from csp.constants import NONCE, SELF
from decouple import Csv, config
from django_auth_ldap.config import LDAPSearch

DEFAULT_AUTO_FIELD = "django.db.models.AutoField"

# Repo root (manage.py, .env, logs/, docs/ live here; templates/ and static/
# live inside the app package at src/pwms/).
# src/pwms/settings.py -> parents[0]=src/pwms, [1]=src, [2]=repo root.
BASE_DIR = Path(__file__).resolve().parents[2]

LOG_DIR = BASE_DIR / "logs"
LOG_DIR.mkdir(parents=True, exist_ok=True)

# Quick-start development settings - unsuitable for production
# See https://docs.djangoproject.com/en/6.1/howto/deployment/checklist/

# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY = config("SECRET_KEY")

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = config("DEBUG", default=False, cast=bool)

ALLOWED_HOSTS = config("ALLOWED_HOSTS", default="127.0.0.1,localhost", cast=Csv())

SERVER = config("SERVER", default="LOCAL")

if SERVER == "DEV":
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
    CSRF_TRUSTED_ORIGINS = ["https://workflows-dev.parliament.gov.za"]
elif SERVER == "PROD":
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
    CSRF_TRUSTED_ORIGINS = ["https://workflows.parliament.gov.za"]
else:
    CSRF_TRUSTED_ORIGINS = []

# Security headers
SECURE_SSL_REDIRECT = config("SECURE_SSL_REDIRECT", default=False, cast=bool)
# Django sends HSTS only on requests it sees as secure. In production TLS is
# terminated at the edge, so the reverse proxy must forward
# `X-Forwarded-Proto: https` (see deploy/nginx/pwms.conf.example).
SECURE_HSTS_SECONDS = config("SECURE_HSTS_SECONDS", default=31536000, cast=int)
# `parliament.gov.za` is a shared wildcard. Extending HSTS to subdomains or
# submitting for preload affects every host under it, so both are opt-in only.
SECURE_HSTS_INCLUDE_SUBDOMAINS = config(
    "SECURE_HSTS_INCLUDE_SUBDOMAINS", default=False, cast=bool
)
SECURE_HSTS_PRELOAD = config("SECURE_HSTS_PRELOAD", default=False, cast=bool)
# `check --deploy` warns when the two HSTS extensions above are False (W005,
# W021). That is deliberate here: extending HSTS to every
# `*.parliament.gov.za` host, or submitting the shared wildcard for preload,
# requires a domain-wide decision. Silence only these two advisory checks.
SILENCED_SYSTEM_CHECKS = ["security.W005", "security.W021"]
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_BROWSER_XSS_FILTER = True
SESSION_COOKIE_SECURE = config("SESSION_COOKIE_SECURE", default=True, cast=bool)
CSRF_COOKIE_SECURE = config("CSRF_COOKIE_SECURE", default=True, cast=bool)
SESSION_COOKIE_HTTPONLY = config("SESSION_COOKIE_HTTPONLY", default=True, cast=bool)
X_FRAME_OPTIONS = "DENY"
SESSION_COOKIE_SAMESITE = config("SESSION_COOKIE_SAMESITE", default="Lax")
# Content Security Policy (django-csp) - new format
CONTENT_SECURITY_POLICY = {
    "DIRECTIVES": {
        "base-uri": (SELF,),
        "connect-src": (SELF,),
        "default-src": (SELF,),
        "font-src": (SELF, "data:", "https://use.typekit.net"),
        "form-action": (SELF,),
        "frame-ancestors": ("'none'",),
        "img-src": (SELF, "data:", "https://p.typekit.net"),
        "manifest-src": (SELF,),
        "object-src": ("'none'",),
        "script-src": (SELF, NONCE),
        "style-src": (
            SELF,
            NONCE,
            "https://use.typekit.net",
            "https://p.typekit.net",
        ),
        "worker-src": (SELF,),
        "style-src-attr": ["'unsafe-inline'"],
        "script-src-attr": ["'unsafe-inline'"],  # only until the handlers are rewritten
    }
}

# After defining the default CONTENT_SECURITY_POLICY (the strict one)
if SERVER == "DEV" or DEBUG:
    # Relax the policy for local development
    CONTENT_SECURITY_POLICY = {
        "DIRECTIVES": {
            "default-src": (SELF, "'unsafe-inline'", "'unsafe-eval'", "*"),
            "script-src": (SELF, "'unsafe-inline'", "'unsafe-eval'", "*"),
            "style-src": (SELF, "'unsafe-inline'", "*"),
            "img-src": (SELF, "data:", "*"),
            "font-src": (SELF, "data:", "*"),
            "connect-src": (SELF, "*"),
            "frame-ancestors": (SELF,),
            "object-src": ("'none'",),
            "base-uri": (SELF,),
            "form-action": (SELF,),
            "manifest-src": (SELF,),
            "worker-src": (SELF,),
        }
    }


# Application definition

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "auditlog",
    "background_task",
    "chartjs",
    "django_htmx",
    "django_flatpickr",
    "lucide",
    "mptt",
    "ninja",
    "csp",
    # "django_extensions",
    "pwms",  # ← custom app config for auditlog wiring
    "pwms.api",  # partner-facing Django-Ninja API
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "csp.middleware.CSPMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    # Login-required-by-default for the site. Public routes opt out with the
    # login_not_required decorator (see the home view); API/admin namespaces
    # manage their own authentication (see pwms.middleware).
    "pwms.middleware.SiteLoginRequiredMiddleware",
    "auditlog.middleware.AuditlogMiddleware",  # Add after AuthenticationMiddleware
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    "django_htmx.middleware.HtmxMiddleware",
    # Appends an ApiUsageLog row for every /api/v1/ request. It only reads the
    # response, so its position is not security-sensitive.
    "pwms.api.middleware.ExternalApiUsageLogMiddleware",
]

# if SERVER == "DEV" or DEBUG:
# Remove the CSP middleware for local development
# MIDDLEWARE = [
#     m for m in MIDDLEWARE if m != "csp.middleware.CSPMiddleware"
# ]
# Or simply skip installing the app
# INSTALLED_APPS = [app for app in INSTALLED_APPS if app != "csp"]

# External (partner) API
#
# The public API lives in the ``pwms.api`` Django-Ninja app and is
# mounted at ``EXTERNAL_API_PREFIX``. Unlike the removed DRF API it has no
# session/basic login: callers are registered applications that exchange a
# client id/secret for a short-lived access token.
EXTERNAL_API_PREFIX = "/api/v1/"
EXTERNAL_API_ACCESS_TOKEN_TTL_MINUTES = config(
    "EXTERNAL_API_ACCESS_TOKEN_TTL_MINUTES", default=60, cast=int
)
EXTERNAL_API_REFRESH_TOKEN_TTL_MINUTES = config(
    "EXTERNAL_API_REFRESH_TOKEN_TTL_MINUTES", default=1440, cast=int
)
# Access-token signing key. Defaults to SECRET_KEY; set a separate value to allow
# rotating app tokens without invalidating sessions/password-reset links.
EXTERNAL_API_SIGNING_KEY = config("EXTERNAL_API_SIGNING_KEY", default=SECRET_KEY)
# IP-scoped ceiling for POST /api/v1/auth/token/ (and refresh/revoke).
EXTERNAL_API_TOKEN_THROTTLE_RATE = config(
    "EXTERNAL_API_TOKEN_THROTTLE_RATE", default="20/min"
)
# Default per-client requests/minute; each ApiClient row can override it.
EXTERNAL_API_DEFAULT_RATE_LIMIT_PER_MINUTE = config(
    "EXTERNAL_API_DEFAULT_RATE_LIMIT_PER_MINUTE", default=60, cast=int
)
EXTERNAL_API_MAX_PAGE_SIZE = config("EXTERNAL_API_MAX_PAGE_SIZE", default=100, cast=int)

# Bill update webhook
#
# Every Bill create / edit / status change is posted to a webhook (see
# ``pwms.services.bill_updates``) after the change is saved. The default target
# is the testing receiver this project mounts at ``/api/v1/bill-updates/``; set
# ``BILL_UPDATE_ENDPOINT_URL`` to the partner system's URL when it is ready and
# the log shape does not change. The bearer token authenticates the post to the
# receiver — leave it blank and the receiver rejects every post.
BILL_UPDATE_WEBHOOK_ENABLED = config(
    "BILL_UPDATE_WEBHOOK_ENABLED", default=True, cast=bool
)
BILL_UPDATE_ENDPOINT_URL = config("BILL_UPDATE_ENDPOINT_URL", default="")
BILL_UPDATE_WEBHOOK_TOKEN = config("BILL_UPDATE_WEBHOOK_TOKEN", default="")
BILL_UPDATE_WEBHOOK_TIMEOUT = config(
    "BILL_UPDATE_WEBHOOK_TIMEOUT", default=10, cast=int
)
# The receiver posts its rejection decision back to the sender's API. Blank
# derives the testing endpoint in this project; point it at the partner's
# rejection route in a split deployment.
BILL_UPDATE_REJECTION_ENDPOINT_URL = config(
    "BILL_UPDATE_REJECTION_ENDPOINT_URL", default=""
)

ROOT_URLCONF = "pwms.root_urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        # App templates dir is also on the *filesystem* loader (checked before
        # app directories), so admin template overrides in
        # src/pwms/templates/admin/ win over django.contrib.admin's defaults.
        "DIRS": [BASE_DIR / "src" / "pwms" / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "csp.context_processors.nonce",
                # Powers the dynamic "Create a workflow" nav menu (creatable types).
                "pwms.navigation.navigation",
                # Unread count + recent alerts for the bell in the site chrome.
                "pwms.notifications.alerts",
            ],
            "builtins": [
                "lucide.templatetags.lucide",
                "pwms.templatetags.pwms_extras",
            ],
        },
    },
]

WSGI_APPLICATION = "pwms.wsgi.application"

# Database
# https://docs.djangoproject.com/en/6.1/ref/settings/#databases

DATABASES = {
    # "default": {
    #     "ENGINE": "django.db.backends.sqlite3",
    #     "NAME": BASE_DIR / "db.sqlite3",
    # }
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": config("PG_DB"),
        "USER": config("PG_USERNAME"),
        "PASSWORD": config("PG_PASSWORD"),
        "HOST": config("PG_HOST"),
        "PORT": config("PG_PORT"),
        "DISABLE_SERVER_SIDE_CURSORS": True,
    }
}

# Cache / throttling.
#
# The external API's per-key rate limit is only exact when every gunicorn
# worker shares one counter store. Set REDIS_URL to a redis:// or rediss://
# URL in deployment (e.g. redis://127.0.0.1:6379/1) and the stock Django Redis
# backend is used. When REDIS_URL is blank the project falls back to
# LocMemCache, so a bare checkout, CI without Redis, and local tests still
# boot; throttling is then per process.
REDIS_URL = config("REDIS_URL", default="")
CACHE_KEY_PREFIX = config("CACHE_KEY_PREFIX", default="pwms")
CACHE_TIMEOUT = config("CACHE_TIMEOUT", default=300, cast=int)
REDIS_SOCKET_TIMEOUT = config("REDIS_SOCKET_TIMEOUT", default=2.0, cast=float)
REDIS_CONNECT_TIMEOUT = config("REDIS_CONNECT_TIMEOUT", default=2.0, cast=float)

if REDIS_URL:
    CACHES = {
        "default": {
            "BACKEND": "django.core.cache.backends.redis.RedisCache",
            "LOCATION": REDIS_URL,
            "KEY_PREFIX": CACHE_KEY_PREFIX,
            "TIMEOUT": CACHE_TIMEOUT,
            "OPTIONS": {
                # Keep a Redis outage from stalling every request; the throttle
                # classes log the failure and fail open (see api).
                "socket_timeout": REDIS_SOCKET_TIMEOUT,
                "socket_connect_timeout": REDIS_CONNECT_TIMEOUT,
                "health_check_interval": 30,
            },
        }
    }
else:
    CACHES = {
        "default": {
            "BACKEND": "django.core.cache.backends.locmem.LocMemCache",
            "LOCATION": "pwms-locmem",
            "KEY_PREFIX": CACHE_KEY_PREFIX,
            "TIMEOUT": CACHE_TIMEOUT,
        }
    }

# Password validation
# https://docs.djangoproject.com/en/6.1/ref/settings/#auth-password-validators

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

# Internationalization
# https://docs.djangoproject.com/en/6.1/topics/i18n/

LANGUAGE_CODE = "en-za"

TIME_ZONE = "Africa/Johannesburg"

USE_I18N = True

USE_TZ = True

# Static files (CSS, JavaScript, Images)
# https://docs.djangoproject.com/en/6.1/howto/static-files/

STATIC_URL = "/static/"
# Static lives in the app package (src/pwms/static) and is auto-discovered.
STATIC_ROOT = BASE_DIR / "staticfiles"
MEDIA_ROOT = BASE_DIR / "media"
MEDIA_URL = "/media/"

# Directory listings (the all-groups and people browse pages).
#
# ``DIRECTORY_PAGE_SIZE`` is the size those listings open at; it is env-driven so
# a deployment can tune it without a code change. ``DIRECTORY_PAGE_SIZES`` are the
# sizes the "Per page" control offers, and a reader may pick any of them for a
# single request; the configured default is always offered too, so a non-default
# ``DIRECTORY_PAGE_SIZE`` still shows up (and stays selected).
DIRECTORY_PAGE_SIZE = config("DIRECTORY_PAGE_SIZE", default=25, cast=int)
DIRECTORY_PAGE_SIZES = (10, 25, 50, 100)

# Date/time pickers (django-flatpickr).
# https://django-flatpickr.readthedocs.io/
# The flatpickr build and the package's own glue script are vendored under
# static/vendor/flatpickr, so the pickers never depend on a CDN at runtime.
# Both keys name that one directory because the package builds every media URL
# by appending a fixed file name to them.
DJANGO_FLATPICKR = {
    "flatpickr_cdn_url": "vendor/flatpickr/",  # + flatpickr.min.{js,css}
    "app_static_url": "vendor/flatpickr/",  # + js/django-flatpickr.js
}

# Email
# https://docs.djangoproject.com/en/6.1/topics/email/#topic-email-configuration

# Development delivery: outbound alerts are printed to the console rather than
# sent (see pwms.notifications). Swapping in the SMTP backend is the only change
# needed to start delivering them for real.
#
# Alert email is *queued*, not sent inline, so `manage.py process_tasks` (the
# django-background-tasks worker configured below) has to be running for
# anything to go out. That worker is also what retries a transient failure.

# if DEBUG:
#     MAILERS = {
#         "default": {
#             "BACKEND": "django.core.mail.backends.console.EmailBackend",
#         },
#     }
# else:
#     EMAIL_BACKEND = config(
#         "EMAIL_BACKEND", default="django.core.mail.backends.console.EmailBackend"
#     )
#     EMAIL_HOST = config("EMAIL_HOST", default="localhost")
#     DEFAULT_FROM_EMAIL = config(
#         "DEFAULT_FROM_EMAIL", default="noreply@parliament.gov.za"
#     )

if SERVER == "DEV" or SERVER == "LOCAL":
    EMAIL_BACKEND = "django.core.mail.backends.smtp.EmailBackend"
    EMAIL_HOST = "localhost"
    EMAIL_PORT = 1025
    EMAIL_USE_TLS = False
elif SERVER == "PROD":
    EMAIL_BACKEND = config(
        "EMAIL_BACKEND",
        default="django.core.mail.backends.smtp.EmailBackend",
    )
    EMAIL_HOST = config("EMAIL_HOST", default="localhost")
else:
    EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"

DEFAULT_FROM_EMAIL = config(
    "DEFAULT_FROM_EMAIL",
    default="noreply@parliament.gov.za",
)


# Sender for outbound alerts, and the base URL used to make the links in those
# alerts absolute (the in-app bell uses site-relative paths). Both default to
# values that suit a local runserver.
DEFAULT_FROM_EMAIL = config("DEFAULT_FROM_EMAIL", default="noreply@parliament.gov.za")
PWMS_BASE_URL = config("PWMS_BASE_URL", default="http://localhost:8000")

# The Meetings calendar's week begins on this day. Accepts a weekday name
# ("monday" … "sunday") or an index (0 = Monday … 6 = Sunday); anything
# unrecognised falls back to Monday. Readers can override it per session with the
# calendar's "Week starts" control (a `week_start` query parameter).
MEETING_CALENDAR_WEEK_START = config("MEETING_CALENDAR_WEEK_START", default="monday")

# For Production Server
# EMAIL_BACKEND = config(
#     "EMAIL_BACKEND", default="django.core.mail.backends.console.EmailBackend"
# )
# EMAIL_HOST = config("EMAIL_HOST", default="localhost")
# DEFAULT_FROM_EMAIL = config("DEFAULT_FROM_EMAIL", default="noreply@parliament.gov.za")

# Authentication backends
# Active Directory first: credentials live in the directory. Order matters -
# Django tries each backend until one returns a user, so LDAP gets the first
# look at every password and the local backend catches whatever it cannot serve
# (identities with no AD account, and a break-glass superuser while the
# directory is unreachable). Keep both: LDAPBackend is not a ModelBackend, so
# `is_superuser` and staff permissions are only answered by the second entry.
AUTHENTICATION_BACKENDS = [
    "pwms.backends.GracefulLDAPBackend",  # Active Directory, stands aside if down
    "pwms.backends.FallbackModelBackend",  # local database fallback with logging
]

# Custom user model
AUTH_USER_MODEL = "pwms.User"

# Login URLs
LOGIN_URL = "/pwms/login/"
LOGIN_REDIRECT_URL = "/pwms/"
LOGOUT_REDIRECT_URL = "/pwms/login/"

# Identity-number encryption keys (see pwms.models.users.User.set_idno).
#
# An ID number is never stored in plain text: `idno_hmac` is a keyed SHA-256
# digest that gives the row a unique, searchable key, and `idno_encrypted` holds
# the recoverable value.
#
# Both are read from the environment and neither has a default. That is
# deliberate. The model reads them with `getattr(settings, ..., None)`, so an
# undeclared setting turns `set_idno` into a silent no-op: every row keeps an
# empty `idno_hmac`, nothing is encrypted, and `sync_users_oracle`'s deactivation
# pass is left matching against an empty candidate set. Failing loudly at
# startup is the lesser evil.
IDNO_HMAC_KEY = config("IDNO_HMAC_KEY")
IDNO_ENC_KEY = config("IDNO_ENC_KEY")

# Background tasks configuration
MAX_ATTEMPTS = 3
BACKGROUND_TASK_RUN_ASYNC = True

# Background tasks settings
BACKGROUND_TASK_ASYNC_THREADS = 4

# Background task priority
BACKGROUND_TASK_PRIORITY_ORDERING = "DESC"

# File upload settings
FILE_UPLOAD_MAX_MEMORY_SIZE = 50 * 1024 * 1024  # 50MB
DATA_UPLOAD_MAX_MEMORY_SIZE = 50 * 1024 * 1024  # 50MB

# Basic logging configuration
LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,  # ← very important!
    "formatters": {
        # Python falls back to a bare ``%(message)s`` formatter when a handler
        # declares none, leaving ``pwms.log`` with no timestamp, level or
        # logger name. Name the shape explicitly so every record is attributable.
        "standard": {
            "format": "%(asctime)s - %(levelname)s - [%(name)s] - %(message)s",
        },
    },
    "handlers": {
        "console": {
            "class": "logging.StreamHandler",
        },
        "file": {
            "class": "logging.FileHandler",
            # the log file will be created in the logs directory
            "filename": LOG_DIR / "pwms.log",
            "formatter": "standard",
        },
    },
    "loggers": {
        "": {  # ← root logger = catch-all
            "handlers": ["file", "console"],
            "level": "INFO",  # or 'DEBUG' if you want even more
        },
        "django": {  # optional – keep Django quieter
            "level": "WARNING",
            "handlers": ["file", "console"],
            "propagate": False,
        },
        # ``httpx`` logs every Graph HTTP call at INFO, which dominated
        # pwms.log. It has no handlers of its own, so only the level changes:
        # warnings and errors still reach the root handlers above.
        "httpx": {
            "level": "WARNING",
        },
    },
}

# SharePoint Graph API Configuration
SHAREPOINT_CLIENT_ID = config("CLIENT_ID", default="")
SHAREPOINT_CLIENT_SECRET = config("CLIENT_SECRET", default="")
SHAREPOINT_TENANT_ID = config("TENANT_ID", default="")
SHAREPOINT_TOKEN_URL = (
    f"https://login.microsoftonline.com/{SHAREPOINT_TENANT_ID}/oauth2/v2.0/token"
)
SHAREPOINT_SCOPE = "https://graph.microsoft.com/.default"

# Workflow diagram paths
WORKFLOW_DIAGRAM_OUTPUT_DIR = BASE_DIR / "src/pwms/diagrams"
WORKFLOW_DIAGRAM_DIRS = [
    WORKFLOW_DIAGRAM_OUTPUT_DIR,
    BASE_DIR / "diagrams",
]
# Mermaid Markdown exports land next to the written docs so they render inline
# in GitHub and VS Code. Override per run with `--mermaid-dir` / `--no-mermaid`.
WORKFLOW_DIAGRAM_DOCS_DIR = BASE_DIR / "src/pwms/docs"

# Group hierarchy diagrams rendered by `manage.py generate_group_tree`.
GROUP_TREE_OUTPUT_DIR = BASE_DIR / "src/pwms/diagrams"

# === LDAP / Active Directory authentication ===
#
# Active Directory holds the credentials; PWMS holds the identity record that
# sync_users_oracle maintains. Authentication only - nothing below grants
# authorisation, which stays with Role/GroupMembership (pwms.models.permissions).
#
# Every value is optional so the project still boots and the test suite still
# runs without a directory: pwms.backends.GracefulLDAPBackend returns None
# immediately unless a server URI *and* a user search are configured, and login
# then falls through to the local backend.
#
# Deliberately NOT configured:
#   * AUTH_LDAP_MIRROR_GROUPS / AUTH_LDAP_FIND_GROUP_PERMS - these mirror AD
#     groups into django.contrib.auth.Group and load permissions from them.
#     PWMS authorises through Role/GroupMembership instead, so mirroring would
#     fill auth_group with rows nothing reads and add a directory round trip to
#     permission checks that do not consult it.
#   * AUTH_LDAP_ALWAYS_UPDATE_USER - names, emails and memberships are owned by
#     the nightly ERP sync, so refreshing them from AD at every login would have
#     the two systems overwriting each other. AD populates a user only when it
#     creates the account.
#   * AUTH_LDAP_USER_ATTR_MAP["username"] - the ERP owns this field (the sync
#     writes the lower-cased Oracle username). Letting AD rewrite it on login
#     would rename an ERP-owned row, so the backend matches sAMAccountName to it
#     case-insensitively instead: pwms.backends.GracefulLDAPBackend.
ldap.set_option(
    ldap.OPT_X_TLS_REQUIRE_CERT, ldap.OPT_X_TLS_ALLOW
)  # matches the per-connection option

# LDAP Server Configuration
AUTH_LDAP_SERVER_URI = config("AUTH_LDAP_SERVER_URI", default="")
AUTH_LDAP_BIND_DN = config("AUTH_LDAP_BIND_DN", default="")
AUTH_LDAP_BIND_PASSWORD = config("AUTH_LDAP_BIND_PASSWORD", default="")
AUTH_LDAP_BASE_DN = config("AUTH_LDAP_BASE_DN", default="")

AUTH_LDAP_ALWAYS_UPDATE_USER = False
# Encrypt the connection with STARTTLS rather than an ldaps:// URI. Off by
# default: plain ldap:// is what the internal server is reached over.
AUTH_LDAP_START_TLS = config("AUTH_LDAP_START_TLS", default=False, cast=bool)
# Cache the username -> DN search, which is otherwise an extra round trip on
# every login. Only the lookup is cached; the password is always checked against
# the directory.
AUTH_LDAP_CACHE_TIMEOUT = 3600
# No LDAP-groups-only permission loading, for the reason given above.
AUTH_LDAP_AUTHORIZE_ALL_USERS = False
AUTH_LDAP_FIND_GROUP_PERMS = False

# === Essential options for Active Directory ===
AUTH_LDAP_CONNECTION_OPTIONS = {
    ldap.OPT_REFERRALS: 0,  # AD referrals break everything if not disabled
    # The sign-in form waits on this connection, so fail fast and let the local
    # backend take over instead of tying up a worker.
    ldap.OPT_NETWORK_TIMEOUT: 3,
    ldap.OPT_TIMEOUT: 3,  # Overall operation timeout
    # This tells OpenSSL/python-ldap to skip CA verification
    # Perfectly safe when you fully control both ends (internal AD)
    ldap.OPT_X_TLS_REQUIRE_CERT: ldap.OPT_X_TLS_ALLOW,
}

if AUTH_LDAP_SERVER_URI and AUTH_LDAP_BASE_DN:
    # Finding a user's DN requires a search base. The filter accepts the account
    # name, the user principal name and the mail address, because people sign in
    # with whichever of the three they know; all three resolve to the same
    # directory entry.
    AUTH_LDAP_USER_SEARCH = LDAPSearch(
        AUTH_LDAP_BASE_DN,
        ldap.SCOPE_SUBTREE,
        "(|(sAMAccountName=%(user)s)(userPrincipalName=%(user)s)(mail=%(user)s))",
    )

    # Attributes AD owns for a *newly created* account. AD does not populate
    # every attribute on every account, and django-auth-ldap logs a warning and
    # leaves the field alone when one is missing, so this cannot fail a login.
    AUTH_LDAP_USER_ATTR_MAP = {
        "first_name": "givenName",
        "last_name": "sn",
        "email": "mail",
    }

BILL_DRIVE = config("BILL_DRIVE", default="")
BILL_FOLDER = config("BILL_FOLDER", default="")

# Per-workflow-type SharePoint folders for the Events tab's document browser.
# Keys are WorkflowType.name; each entry names a Graph drive and the folder
# (item) id inside it, plus an optional "name" used as the UI label. An empty
# folder id means the drive root. A type without an entry (or without a drive
# id) still browses the user's sites; it simply has no default folder. Bills
# open on and upload into their own B-number folder instead of this map.
WORKFLOW_TYPE_SHAREPOINT_LOCATIONS = {
    "Delegation Report": {
        "drive_id": config("WORKFLOW_DELEGATION_REPORT_DRIVE", default=""),
        "folder_id": config("WORKFLOW_DELEGATION_REPORT_FOLDER", default=""),
    },
    "International Resolution": {
        "drive_id": config("WORKFLOW_INTERNATIONAL_RESOLUTION_DRIVE", default=""),
        "folder_id": config("WORKFLOW_INTERNATIONAL_RESOLUTION_FOLDER", default=""),
    },
    "International Agreement": {
        "drive_id": config("WORKFLOW_INTERNATIONAL_AGREEMENT_DRIVE", default=""),
        "folder_id": config("WORKFLOW_INTERNATIONAL_AGREEMENT_FOLDER", default=""),
    },
    "Meeting": {
        "drive_id": config("WORKFLOW_MEETING_DRIVE", default=""),
        "folder_id": config("WORKFLOW_MEETING_FOLDER", default=""),
    },
}
