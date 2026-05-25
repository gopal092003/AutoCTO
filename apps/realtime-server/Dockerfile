# =========================================================
# AutoCTO Realtime Server
# =========================================================

FROM python:3.12-slim


# =========================================================
# Environment
# =========================================================

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV APP_HOME=/app
ENV PORT=8090


# =========================================================
# System Dependencies
# =========================================================

RUN apt-get update && apt-get install -y \
    build-essential \
    curl \
    git \
    && rm -rf /var/lib/apt/lists/*


# =========================================================
# Working Directory
# =========================================================

WORKDIR ${APP_HOME}


# =========================================================
# Dependency Installation
# =========================================================

COPY pyproject.toml ./

RUN pip install --upgrade pip setuptools wheel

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
    logs \
    sockets \
    cache


# =========================================================
# Non-Root User
# =========================================================

RUN useradd --create-home \
    --shell /bin/bash \
    autocto

RUN chown -R autocto:autocto \
    ${APP_HOME}

USER autocto


# =========================================================
# Healthcheck
# =========================================================

HEALTHCHECK --interval=30s \
             --timeout=5s \
             --start-period=20s \
             --retries=3 \
    CMD curl --fail \
    http://localhost:${PORT}/health \
    || exit 1


# =========================================================
# Networking
# =========================================================

EXPOSE 8090


# =========================================================
# Runtime Configuration
# =========================================================

ENV UVICORN_HOST=0.0.0.0
ENV UVICORN_PORT=8090


# =========================================================
# Launch
# =========================================================

CMD [
    "python",
    "-m",
    "autocto_realtime_server.main"
]