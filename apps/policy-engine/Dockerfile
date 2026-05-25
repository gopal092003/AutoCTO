=====================================================
# AUTOCTO POLICY ENGINE
# DOCKERFILE
=====================================================

FROM python:3.12-slim

=====================================================
# ENVIRONMENT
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
# WORKDIR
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
# COPY APPLICATION
=====================================================

COPY . .

=====================================================
# DIRECTORY SETUP
=====================================================

RUN mkdir -p \
    /var/log/autocto \
    /tmp/autocto-policy-logs && \
    chown -R ${APP_USER}:${APP_USER} \
    ${APP_HOME} \
    /var/log/autocto \
    /tmp/autocto-policy-logs

=====================================================
# POLICY FILES
=====================================================

RUN mkdir -p \
    ${APP_HOME}/execution-policies \
    ${APP_HOME}/ai-policies \
    ${APP_HOME}/compliance

=====================================================
# NETWORK
=====================================================

EXPOSE 8095

=====================================================
# HEALTHCHECK
=====================================================

HEALTHCHECK \
    --interval=30s \
    --timeout=10s \
    --start-period=20s \
    --retries=3 \
    CMD curl --fail http://localhost:8095/health || exit 1

=====================================================
# RUNTIME ENVIRONMENT
=====================================================

ENV OPA_BASE_URL=http://opa:8181

ENV POLICY_LOG_DIRECTORY=/tmp/autocto-policy-logs

ENV PYTHONPATH=${APP_HOME}/src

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
    "8095"
]