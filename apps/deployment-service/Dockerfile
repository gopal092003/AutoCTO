# =====================================================
# BASE IMAGE
# =====================================================

FROM python:3.12-slim

# =====================================================
# ENVIRONMENT VARIABLES
# =====================================================

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV APP_HOME=/app
ENV PORT=8080

# =====================================================
# SYSTEM DEPENDENCIES
# =====================================================

RUN apt-get update && apt-get install -y \
    build-essential \
    curl \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# =====================================================
# WORKING DIRECTORY
# =====================================================

WORKDIR ${APP_HOME}

# =====================================================
# PYTHON DEPENDENCIES
# =====================================================

COPY pyproject.toml ./pyproject.toml

RUN pip install --upgrade pip setuptools wheel

RUN pip install \
    fastapi \
    uvicorn \
    httpx \
    pydantic \
    aiofiles \
    pyyaml

# =====================================================
# APPLICATION FILES
# =====================================================

COPY src ./src
COPY providers ./providers
COPY health ./health
COPY envs ./envs
COPY main.py ./main.py

# =====================================================
# RUNTIME DIRECTORIES
# =====================================================

RUN mkdir -p /tmp/autocto-deployment-envs

# =====================================================
# NON ROOT USER
# =====================================================

RUN useradd --create-home --shell /bin/bash autocto

RUN chown -R autocto:autocto ${APP_HOME}

USER autocto

# =====================================================
# NETWORK
# =====================================================

EXPOSE 8080

# =====================================================
# HEALTHCHECK
# =====================================================

HEALTHCHECK --interval=30s \
    --timeout=10s \
    --start-period=15s \
    --retries=3 \
    CMD curl --fail http://localhost:8080/health || exit 1

# =====================================================
# ENTRYPOINT
# =====================================================

CMD ["python", "main.py"]