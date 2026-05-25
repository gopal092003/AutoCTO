FROM python:3.12-slim


ENV PYTHONDONTWRITEBYTECODE=1

ENV PYTHONUNBUFFERED=1

ENV PYTHONPATH=/app


WORKDIR /app


RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        build-essential \
        gcc \
    && rm -rf /var/lib/apt/lists/*


COPY pyproject.toml ./


RUN pip install --upgrade pip setuptools wheel


RUN pip install .


COPY . .


RUN useradd --create-home --shell /bin/bash autocto


RUN chown -R autocto:autocto /app


USER autocto


EXPOSE 8000


HEALTHCHECK --interval=30s --timeout=10s --start-period=15s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health')"


CMD [
    "uvicorn",
    "main:app",
    "--host",
    "0.0.0.0",
    "--port",
    "8000",
    "--workers",
    "1"
]