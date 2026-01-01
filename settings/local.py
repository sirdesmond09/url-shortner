import os

from .base import *

DEBUG = True
ALLOWED_HOSTS = ["*"]

# Development mode - bypasses all plan limit checks
IN_DEVELOPMENT = True

# Email configuration for local development with Mailpit
EMAIL_BACKEND = "django.core.mail.backends.smtp.EmailBackend"
EMAIL_HOST = "mailpit"
EMAIL_PORT = 1025
EMAIL_USE_TLS = False
EMAIL_USE_SSL = False
EMAIL_HOST_USER = ""
EMAIL_HOST_PASSWORD = ""
