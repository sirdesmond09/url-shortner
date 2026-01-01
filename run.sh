#!/bin/bash

# Build the images
docker-compose build

# Start the database in the background
docker-compose up -d db redis

# Wait a few seconds for the database to be ready
sleep 5

# Run migrations and tests
docker-compose run --rm app sh -c "python manage.py makemigrations core && python manage.py migrate && pytest -n auto"

# If tests pass, start all services
if [ $? -eq 0 ]; then
    echo "Tests passed! Starting all services..."
    docker-compose up
else
    echo "Tests failed! Please fix the issues before starting the services."
    exit 1
fi
