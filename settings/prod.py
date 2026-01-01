import os

from .base import *  # noqa

DEBUG = False

ALLOWED_HOSTS = os.getenv("ALLOWED_HOSTS", "").split(",")

# CORS Configuration - Restricted to whitelisted origins only
CORS_ALLOW_ALL_ORIGINS = False
CORS_ORIGIN_WHITELIST = [
    origin.strip()
    for origin in os.getenv("CORS_ORIGIN_WHITELIST", "").split(",")
    if origin.strip()
]
CORS_ALLOWED_ORIGINS = CORS_ORIGIN_WHITELIST.copy()
# CSRF Trusted Origins - Must match CORS whitelist for API requests
CSRF_TRUSTED_ORIGINS = CORS_ORIGIN_WHITELIST.copy()
CORS_ALLOW_HEADERS = [
    "accept",
    "accept-encoding",
    "authorization",
    "content-type",
    "dnt",
    "origin",
    "user-agent",
    "x-csrftoken",
    "x-requested-with",
]

# Security Settings
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_SSL_REDIRECT = True
SECURE_HSTS_SECONDS = 31536000  # 1 year
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_PRELOAD = True
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_BROWSER_XSS_FILTER = True
SECURE_REFERRER_POLICY = "strict-origin-when-cross-origin"
X_FRAME_OPTIONS = "DENY"

# Session Security
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = "Lax"
SESSION_COOKIE_AGE = 86400  # 24 hours
SESSION_EXPIRE_AT_BROWSER_CLOSE = True

# CSRF Security
CSRF_COOKIE_HTTPONLY = True
CSRF_COOKIE_SAMESITE = "Lax"
CSRF_USE_SESSIONS = True

# Additional Security Headers
SECURE_CROSS_ORIGIN_OPENER_POLICY = "same-origin"

# Production Security - Hide sensitive error details
DEBUG_PROPAGATE_EXCEPTIONS = False

if DEBUG:
    import warnings

    warnings.warn(
        "DEBUG is True in production! This is a security risk.",
        RuntimeWarning,
    )

REST_FRAMEWORK = REST_FRAMEWORK.copy()  # noqa: F405
REST_FRAMEWORK["DEFAULT_THROTTLE_CLASSES"] = [
    "rest_framework.throttling.AnonRateThrottle",
    "rest_framework.throttling.UserRateThrottle",
]

REST_FRAMEWORK["DEFAULT_THROTTLE_RATES"] = {
    **REST_FRAMEWORK.get("DEFAULT_THROTTLE_RATES", {}),
    "anon": "100/hour",  # Anonymous users: 100 requests per hour
    "user": "1000/hour",  # Authenticated users: 1000 requests per hour
    "password_reset": "1/3m",
    "resend_email_token": "1/3m",
}


# ADMIN_ALLOWED_IPS = [
#     ip.strip()
#     for ip in os.getenv("ADMIN_ALLOWED_IPS", "").split(",")
#     if ip.strip()
# ]


DATA_UPLOAD_MAX_MEMORY_SIZE = 10 * 1024 * 1024  # 10 MB
DATA_UPLOAD_MAX_NUMBER_FIELDS = 1000
FILE_UPLOAD_MAX_MEMORY_SIZE = 10 * 1024 * 1024  # 10 MB

