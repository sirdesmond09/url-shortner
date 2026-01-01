DJANGO_SETTINGS_MODULE=settings.test docker compose run --rm app sh -c "python manage.py makemigrations && python manage.py migrate && pytest -n auto"
