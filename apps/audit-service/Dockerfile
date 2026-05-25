=====================================================
# AUTOCTO AUDIT SERVICE
# DOCKERFILE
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

=====================================================
# SYSTEM DEPENDENCIES
=====================================================

RUN apt-get update && \
    apt-get install -y --no-install-recommends \
        build-essential \
        curl \
        git \
        ca-certificates && \
    rm -rf /var/lib/apt/lists/*

=====================================================
# APPLICATION USER
=====================================================

RUN useradd \
    --create-home \
    --shell /bin/bash \
    ${APP_USER}

=====================================================
# WORKING DIRECTORY
=====================================================

WORKDIR ${APP_HOME}

=====================================================
# COPY DEPENDENCY FILES
=====================================================

COPY pyproject.toml ./

=====================================================
# INSTALL PYTHON DEPENDENCIES
=====================================================

RUN pip install --upgrade pip && \
    pip install .

=====================================================
# COPY APPLICATION FILES
=====================================================

COPY . .

=====================================================
# DIRECTORY SETUP
=====================================================

RUN mkdir -p \
    /var/log/autocto \
    /tmp/autocto-audit-logs \
    /tmp/autocto-audit-exports && \
    chown -R ${APP_USER}:${APP_USER} \
    ${APP_HOME} \
    /var/log/autocto \
    /tmp/autocto-audit-logs \
    /tmp/autocto-audit-exports

=====================================================
# NETWORK
=====================================================

EXPOSE 8096

=====================================================
# HEALTHCHECK
=====================================================

HEALTHCHECK \
    --interval=30s \
    --timeout=10s \
    --start-period=20s \
    --retries=3 \
    CMD curl --fail http://localhost:8096/health || exit 1

=====================================================
# RUNTIME ENVIRONMENT
=====================================================

ENV AUDIT_LOG_DIRECTORY=/tmp/autocto-audit-logs

ENV AUDIT_EXPORT_DIRECTORY=/tmp/autocto-audit-exports

ENV AWS_REGION=us-east-1

ENV PYTHONPATH=${APP_HOME}/src

=====================================================
# SECURITY HARDENING
=====================================================

RUN chmod -R 750 \
    /tmp/autocto-audit-logs && \
    chmod -R 750 \
    /tmp/autocto-audit-exports

=====================================================
# USER
=====================================================

USER ${APP_USER}

=====================================================
# ENTRYPOINT
=====================================================

CMD [
    "uvicorn",
    "main:app",
    "--host",
    "0.0.0.0",
    "--port",
    "8096"
]