import os

from dotenv import find_dotenv, load_dotenv
from django.core.asgi import get_asgi_application

# Load environment variables from .env file
load_dotenv(find_dotenv())

os.environ.setdefault(
    "DJANGO_SETTINGS_MODULE", os.getenv("DJANGO_SETTINGS_MODULE", "settings.base")
)

application = get_asgi_application()
