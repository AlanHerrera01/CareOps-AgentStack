# syntax=docker/dockerfile:1

# ---------------------------------------------------------------------------
# CareOps AI backend image
# Build context: ./backend
# Runtime user: careops (UID/GID 10001), no shell, no added capabilities.
# ---------------------------------------------------------------------------

FROM python:3.12.10-slim-bookworm AS builder

ENV PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PIP_NO_CACHE_DIR=1 \
    PYTHONDONTWRITEBYTECODE=1

WORKDIR /build

RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

COPY pyproject.toml ./
COPY app ./app

RUN --mount=type=secret,id=build_ca \
    if [ -s /run/secrets/build_ca ]; then export PIP_CERT=/run/secrets/build_ca; fi \
    && pip install --upgrade pip \
    && pip install --no-compile . \
    && pip uninstall -y pip setuptools wheel

FROM python:3.12.10-slim-bookworm AS runtime

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PATH="/opt/venv/bin:$PATH"

RUN groupadd --gid 10001 careops \
    && useradd --uid 10001 --gid careops --no-create-home \
       --home-dir /app --shell /usr/sbin/nologin careops

WORKDIR /app

COPY --from=builder /opt/venv /opt/venv

USER careops

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/api/v1/health', timeout=3).read()"]

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
