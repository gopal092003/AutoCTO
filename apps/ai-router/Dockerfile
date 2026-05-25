=====================================================
# BASE IMAGE
=====================================================

FROM python:3.12-slim

=====================================================
# ENVIRONMENT VARIABLES
=====================================================

ENV PYTHONDONTWRITEBYTECODE=1

ENV PYTHONUNBUFFERED=1

ENV PIP_NO_CACHE_DIR=1

ENV APP_HOME=/app

ENV APP_USER=autocto

ENV APP_GROUP=autocto

=====================================================
# SYSTEM DEPENDENCIES
=====================================================

RUN apt-get update && apt-get install -y \
    build-essential \
    curl \
    git \
    ca-certificates \
    && rm -rf /var/lib/apt/lists/*

=====================================================
# APPLICATION DIRECTORY
=====================================================

WORKDIR ${APP_HOME}

=====================================================
# CREATE NON-ROOT USER
=====================================================

RUN groupadd --system ${APP_GROUP} && \
    useradd --system --gid ${APP_GROUP} --create-home ${APP_USER}

=====================================================
# COPY PROJECT FILES
=====================================================

COPY pyproject.toml .

COPY providers ./providers

COPY router ./router

COPY streaming ./streaming

COPY main.py .

=====================================================
# INSTALL PYTHON DEPENDENCIES
=====================================================

RUN pip install --upgrade pip setuptools wheel

RUN pip install .

=====================================================
# DIRECTORY PERMISSIONS
=====================================================

RUN chown -R ${APP_USER}:${APP_GROUP} ${APP_HOME}

=====================================================
# SWITCH TO NON-ROOT USER
=====================================================

USER ${APP_USER}

=====================================================
# NETWORK
=====================================================

EXPOSE 8093

=====================================================
# HEALTHCHECK
=====================================================

HEALTHCHECK \
    --interval=30s \
    --timeout=10s \
    --start-period=20s \
    --retries=3 \
    CMD curl --fail http://localhost:8093/health || exit 1

=====================================================
# UVICORN RUNTIME
=====================================================

CMD [
    "uvicorn",
    "main:app",
    "--host",
    "0.0.0.0",
    "--port",
    "8093"
]