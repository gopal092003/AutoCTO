FROM python:3.12-slim


ENV PYTHONDONTWRITEBYTECODE=1

ENV PYTHONUNBUFFERED=1

ENV AUTOCTO_ENV=production

ENV AUTOCTO_SERVICE=plugin-service


WORKDIR /app


RUN apt-get update \
    && apt-get install --yes --no-install-recommends \
        build-essential \
        curl \
    && rm -rf /var/lib/apt/lists/*


COPY pyproject.toml ./


RUN pip install --upgrade pip \
    && pip install poetry


RUN poetry config virtualenvs.create false


RUN poetry install \
    --no-interaction \
    --no-ansi


COPY . .


RUN mkdir -p /app/logs

RUN mkdir -p /app/runtime

RUN mkdir -p /app/plugins

RUN mkdir -p /app/sandboxes

RUN mkdir -p /app/tmp


EXPOSE 8011


HEALTHCHECK \
    --interval=30s \
    --timeout=10s \
    --start-period=20s \
    --retries=5 \
    CMD curl --fail http://localhost:8011/health || exit 1


CMD [
    "python",
    "main.py"
]