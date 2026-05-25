=====================================================
# AUTOCTO SANDBOX RUNTIME
=====================================================

FROM python:3.12-slim

=====================================================
# ENVIRONMENT
=====================================================

ENV PYTHONDONTWRITEBYTECODE=1

ENV PYTHONUNBUFFERED=1

ENV PIP_NO_CACHE_DIR=1

ENV DEBIAN_FRONTEND=noninteractive

ENV SANDBOX_RUNTIME_HOME=/opt/autocto/sandbox-runtime

ENV SANDBOX_RUNTIME_PORT=8095

=====================================================
# SYSTEM DEPENDENCIES
=====================================================

RUN apt-get update && \
    apt-get install -y --no-install-recommends \
    build-essential \
    curl \
    git \
    iptables \
    nftables \
    iproute2 \
    net-tools \
    dnsutils \
    procps \
    ca-certificates \
    jq \
    mount \
    util-linux \
    fuse-overlayfs \
    overlayroot \
    uidmap \
    sudo \
    tini && \
    rm -rf /var/lib/apt/lists/*

=====================================================
# FIRECRACKER DEPENDENCIES
=====================================================

RUN mkdir -p /opt/firecracker

RUN curl -L \
    https://github.com/firecracker-microvm/firecracker/releases/download/v1.7.0/firecracker-v1.7.0-x86_64.tgz \
    -o /tmp/firecracker.tgz && \
    tar -xzf /tmp/firecracker.tgz -C /opt/firecracker && \
    mv /opt/firecracker/release-v1.7.0-x86_64/firecracker-v1.7.0-x86_64 \
    /usr/local/bin/firecracker && \
    chmod +x /usr/local/bin/firecracker && \
    rm -rf /tmp/firecracker.tgz

=====================================================
# GVISOR DEPENDENCIES
=====================================================

RUN curl -L \
    https://storage.googleapis.com/gvisor/releases/release/latest/x86_64/runsc \
    -o /usr/local/bin/runsc && \
    chmod +x /usr/local/bin/runsc

=====================================================
# APPLICATION USER
=====================================================

RUN groupadd -r autocto && \
    useradd -r -g autocto -d ${SANDBOX_RUNTIME_HOME} autocto

=====================================================
# APPLICATION DIRECTORIES
=====================================================

RUN mkdir -p ${SANDBOX_RUNTIME_HOME}

RUN mkdir -p /tmp/autocto-sandboxes

RUN mkdir -p /tmp/autocto-overlay

RUN mkdir -p /var/log/autocto

RUN mkdir -p /var/cache/autocto

RUN chown -R autocto:autocto \
    ${SANDBOX_RUNTIME_HOME}

RUN chown -R autocto:autocto \
    /tmp/autocto-sandboxes

RUN chown -R autocto:autocto \
    /tmp/autocto-overlay

RUN chown -R autocto:autocto \
    /var/log/autocto

RUN chown -R autocto:autocto \
    /var/cache/autocto

=====================================================
# WORKDIR
=====================================================

WORKDIR ${SANDBOX_RUNTIME_HOME}

=====================================================
# PYTHON DEPENDENCIES
=====================================================

COPY pyproject.toml .

RUN pip install --upgrade pip

RUN pip install .

=====================================================
# APPLICATION FILES
=====================================================

COPY src ./src

COPY resource-limits ./resource-limits

COPY filesystem ./filesystem

COPY network ./network

=====================================================
# PYTHON PATH
=====================================================

ENV PYTHONPATH=${SANDBOX_RUNTIME_HOME}/src

=====================================================
# SECURITY SETTINGS
=====================================================

RUN chmod -R 750 \
    ${SANDBOX_RUNTIME_HOME}

=====================================================
# HEALTHCHECK
=====================================================

HEALTHCHECK \
    --interval=30s \
    --timeout=5s \
    --start-period=20s \
    --retries=3 \
    CMD curl -f \
    http://localhost:${SANDBOX_RUNTIME_PORT}/health \
    || exit 1

=====================================================
# NETWORK
=====================================================

EXPOSE 8095

=====================================================
# USER
=====================================================

USER autocto

=====================================================
# ENTRYPOINT
=====================================================

ENTRYPOINT ["/usr/bin/tini", "--"]

=====================================================
# START COMMAND
=====================================================

CMD [
    "uvicorn",
    "main:app",
    "--host",
    "0.0.0.0",
    "--port",
    "8095"
]