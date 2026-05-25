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
    gcc \
    libffi-dev \
    libssl-dev \
    && rm -rf /var/lib/apt/lists/*

=====================================================
# APPLICATION DIRECTORY
=====================================================

WORKDIR ${APP_HOME}

=====================================================
# CREATE NON-ROOT USER
=====================================================

RUN groupadd --system ${APP_GROUP} && \
    useradd \
    --system \
    --gid ${APP_GROUP} \
    --create-home \
    ${APP_USER}

=====================================================
# COPY PROJECT FILES
=====================================================

COPY pyproject.toml .

COPY blocklist ./blocklist

COPY policies ./policies

COPY scanners ./scanners

COPY validators ./validators

COPY main.py .

=====================================================
# INSTALL PYTHON DEPENDENCIES
=====================================================

RUN pip install --upgrade \
    pip \
    setuptools \
    wheel

RUN pip install .

=====================================================
# SECURITY HARDENING
=====================================================

RUN mkdir -p /app/runtime && \
    chmod 755 /app/runtime

RUN chown -R \
    ${APP_USER}:${APP_GROUP} \
    ${APP_HOME}

=====================================================
# SWITCH TO NON-ROOT USER
=====================================================

USER ${APP_USER}

=====================================================
# NETWORK
=====================================================

EXPOSE 8094

=====================================================
# HEALTHCHECK
=====================================================

HEALTHCHECK \
    --interval=30s \
    --timeout=10s \
    --start-period=20s \
    --retries=3 \
    CMD curl --fail http://localhost:8094/health || exit 1

=====================================================
# RUNTIME METADATA
=====================================================

LABEL service="autocto-security-service"

LABEL runtime="python3.12"

LABEL architecture="microservice"

LABEL security.scanning="enabled"

LABEL security.policy-engine="opa-compatible"

=====================================================
# UVICORN RUNTIME
=====================================================

CMD [
    "uvicorn",
    "main:app",
    "--host",
    "0.0.0.0",
    "--port",
    "8094"
]