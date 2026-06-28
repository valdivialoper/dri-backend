# === Stage 1: Build dependencies ===

# Use an official Python runtime as a base image
FROM python:3.12-alpine AS builder

LABEL authors="Science Plan Team"

ARG DJANGO_ENV
ARG DEBUG

ENV DJANGO_ENV=${DJANGO_ENV} \
    PYTHONFAULTHANDLER=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONHASHSEED=random \
    PIP_NO_CACHE_DIR=off \
    PIP_DISABLE_PIP_VERSION_CHECK=on \
    PIP_DEFAULT_TIMEOUT=100 \
    POETRY_VERSION=1.7 \
    POETRY_VIRTUALENVS_CREATE=false

# Install build dependencies
RUN apk --no-cache add \
    build-base \
    jpeg-dev \
    zlib-dev \
    musl-dev \
    python3-dev \
    linux-headers \
    git \
    gcc

# Create a virtual environment and install Python dependencies
WORKDIR /app
COPY science_plan/requirements.txt /app/
RUN pip install --no-cache-dir -r requirements.txt

# === Stage 2: Final Image ===

# Use a minimal image
FROM python:3.12-alpine

# Set environment variables
ENV PYTHONFAULTHANDLER=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONHASHSEED=random \
    PIP_NO_CACHE_DIR=off \
    PIP_DISABLE_PIP_VERSION_CHECK=on \
    PIP_DEFAULT_TIMEOUT=100 \
    POETRY_VERSION=1.7 \
    POETRY_VIRTUALENVS_CREATE=false


RUN apk --update add --no-cache \
    jpeg-dev \
    dos2unix \
    zlib-dev

# Copy Python dependencies from the builder stage
COPY --from=builder /usr/local/lib/python3.12/site-packages/ /usr/local/lib/python3.12/site-packages/


# Copy the rest of the application code
WORKDIR /app
COPY ./science_plan ./science_plan/

# Copy entrypoint script
# COPY entrypoint.sh /app/entrypoint.sh

# Convert Windows-style CRLF to Unix LF
# RUN dos2unix /app/entrypoint.sh

# Ensure script is executable
# RUN chmod +x /app/entrypoint.sh

# Expose port 8080
EXPOSE 8000

# Set the entry point
# CMD ["sh", "./entrypoint.sh"]