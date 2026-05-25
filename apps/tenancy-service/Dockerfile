# =====================================================
# BASE IMAGE
# =====================================================

FROM python:3.12-slim

# =====================================================
# ENVIRONMENT
# =====================================================

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# =====================================================
# SYSTEM DEPENDENCIES
# =====================================================

RUN apt-get update && apt-get install -y \
    build-essential \
    curl \
    && rm -rf /var/lib/apt/lists/*

# =====================================================
# WORKDIR
# =====================================================

WORKDIR /app

# =====================================================
# COPY PROJECT FILES
# =====================================================

COPY pyproject.toml .
COPY src ./src
COPY orgs ./orgs
COPY projects ./projects
COPY permissions ./permissions
COPY billing ./billing
COPY quotas ./quotas
COPY isolation ./isolation
COPY main.py .

# =====================================================
# PYTHON DEPENDENCIES
# =====================================================

RUN pip install --upgrade pip

RUN pip install \
    fastapi \
    uvicorn \
    pydantic \
    pyyaml

# =====================================================
# NETWORK
# =====================================================

EXPOSE 8080

# =====================================================
# HEALTHCHECK
# =====================================================

HEALTHCHECK --interval=30s --timeout=5s --start-period=15s --retries=3 \
  CMD curl --fail http://localhost:8080/health || exit 1

# =====================================================
# STARTUP
# =====================================================

CMD [
  "uvicorn",
  "main:app",
  "--host",
  "0.0.0.0",
  "--port",
  "8080"
]