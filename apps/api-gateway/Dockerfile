# =========================================================
# AutoCTO API Gateway Dockerfile
# =========================================================

FROM python:3.12-slim AS base

# =========================================================
# Environment
# =========================================================

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PIP_NO_CACHE_DIR=1
ENV APP_HOME=/app

# =========================================================
# System Dependencies
# =========================================================

RUN apt-get update && apt-get install -y \
    build-essential \
    curl \
    gcc \
    netcat-openbsd \
    && rm -rf /var/lib/apt/lists/*

# =========================================================
# Working Directory
# =========================================================

WORKDIR ${APP_HOME}

# =========================================================
# Dependency Layer
# =========================================================

COPY pyproject.toml ./

RUN pip install --upgrade pip setuptools wheel

RUN pip install .

# =========================================================
# Application Source
# =========================================================

COPY . .

# =========================================================
# Runtime User
# =========================================================

RUN useradd --create-home --shell /bin/bash autocto

RUN chown -R autocto:autocto ${APP_HOME}

USER autocto

# =========================================================
# Network
# =========================================================

EXPOSE 8000

# =========================================================
# Healthcheck
# =========================================================

HEALTHCHECK --interval=30s \
    --timeout=5s \
    --start-period=20s \
    --retries=3 \
    CMD curl --fail http://localhost:8000/health/live || exit 1

# =========================================================
# Entrypoint
# =========================================================

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]