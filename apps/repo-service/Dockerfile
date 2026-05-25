# =========================================================
# AutoCTO Repository Service
# =========================================================

FROM python:3.12-slim


# =========================================================
# Environment
# =========================================================

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV APP_HOME=/app
ENV PORT=8092


# =========================================================
# System Dependencies
# =========================================================

RUN apt-get update && apt-get install -y \
    build-essential \
    gcc \
    g++ \
    git \
    openssh-client \
    curl \
    ca-certificates \
    && rm -rf /var/lib/apt/lists/*


# =========================================================
# Application Directory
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
# Application Source
# =========================================================

COPY . .


# =========================================================
# Runtime Directories
# =========================================================

RUN mkdir -p \
    workspace \
    hooks \
    runtime \
    logs \
    cache


# =========================================================
# SSH Configuration
# =========================================================

RUN mkdir -p /home/autocto/.ssh && \
    chmod 700 /home/autocto/.ssh

RUN ssh-keyscan github.com \
    >> /etc/ssh/ssh_known_hosts


# =========================================================
# Non-root User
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

ENV REPOSITORY_WORKSPACE=/app/workspace

ENV GITHUB_TOKEN=""

ENV HOOKS_FILE=/app/hooks/definitions.yaml

ENV UVICORN_HOST=0.0.0.0
ENV UVICORN_PORT=8092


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

EXPOSE 8092


# =========================================================
# Launch
# =========================================================

CMD [
    "python",
    "-m",
    "autocto_repo_service.main"
]