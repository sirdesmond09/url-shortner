# Use official Python image.
FROM python:3.11.11-slim

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Set working directory
WORKDIR /app

# Install system dependencies and clean up in one layer to reduce image size
RUN apt-get update && \
    apt-get upgrade -y && \
    apt-get install -y --no-install-recommends \
        gcc \
        g++ \
        binutils \
        python3-venv \
        postgresql-client \
        libpq-dev \
        build-essential \
        && \
    apt-get clean && \
    rm -rf /var/lib/apt/lists/*

# Copy requirements file and install Python dependencies with optimizations
COPY requirements.txt /app/
RUN pip install --upgrade pip setuptools wheel && \
    pip install --no-cache-dir --prefer-binary -r requirements.txt

# Copy project code
COPY . /app/

WORKDIR /app
ENV PYTHONUNBUFFERED 0
ENV PYTHONDONTWRITEBYTECODE=0
ENV PATH="/py/bin:$PATH"

# Expose port
EXPOSE 8000
