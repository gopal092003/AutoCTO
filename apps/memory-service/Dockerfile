# =========================================================
# AutoCTO Memory Service
# =========================================================

FROM python:3.12-slim


# =========================================================
# Environment
# =========================================================

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV APP_HOME=/app
ENV PORT=8091


# =========================================================
# System Dependencies
# =========================================================

RUN apt-get update && apt-get install -y \
    build-essential \
    gcc \
    g++ \
    curl \
    git \
    && rm -rf /var/lib/apt/lists/*


# =========================================================
# Working Directory
# =========================================================

WORKDIR ${APP_HOME}


# =========================================================
# Python Dependencies
# =========================================================

COPY pyproject.toml ./

RUN pip install --upgrade \
    pip \
    setuptools \
    wheel

RUN pip install .


# =========================================================
# Copy Application
# =========================================================

COPY . .


# =========================================================
# Runtime Directories
# =========================================================

RUN mkdir -p \
    runtime \
    cache \
    embeddings \
    logs


# =========================================================
# Security
# =========================================================

RUN useradd \
    --create-home \
    --shell /bin/bash \
    autocto

RUN chown -R autocto:autocto \
    ${APP_HOME}

USER autocto


# =========================================================
# Runtime Configuration
# =========================================================

ENV MONGO_URI=mongodb://mongodb:27017
ENV MONGO_DATABASE=autocto_memory

ENV REDIS_URL=redis://redis:6379/0

ENV QDRANT_HOST=qdrant
ENV QDRANT_PORT=6333

ENV UVICORN_HOST=0.0.0.0
ENV UVICORN_PORT=8091


# =========================================================
# Healthcheck
# =========================================================

HEALTHCHECK --interval=30s \
             --timeout=5s \
             --start-period=25s \
             --retries=3 \
    CMD curl --fail \
    http://localhost:${PORT}/health \
    || exit 1


# =========================================================
# Networking
# =========================================================

EXPOSE 8091


# =========================================================
# Launch
# =========================================================

CMD [
    "python",
    "-m",
    "autocto_memory_service.main"
]