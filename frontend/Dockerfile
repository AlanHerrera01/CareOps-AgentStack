# syntax=docker/dockerfile:1

# ---------------------------------------------------------------------------
# CareOps AI frontend image
# Build context: ./frontend
# The API base URL is a public build argument. Never pass secrets as VITE_*.
# ---------------------------------------------------------------------------

FROM node:24.22.3-alpine AS builder

WORKDIR /app

COPY package.json package-lock.json ./
RUN --mount=type=secret,id=build_ca \
    if [ -s /run/secrets/build_ca ]; then export NODE_EXTRA_CA_CERTS=/run/secrets/build_ca; fi \
    && npm ci --no-audit --no-fund --fetch-retries=1

COPY index.html tsconfig*.json vite.config.ts ./
COPY src/ ./src/
COPY public/ ./public/
ARG VITE_API_BASE_URL=/api/v1
ARG VITE_APP_MODE=demo
RUN case "$VITE_APP_MODE" in demo|api) ;; *) echo "Expected demo or api"; exit 1 ;; esac \
    && npm run build

FROM nginxinc/nginx-unprivileged:1.29.8-alpine AS runtime

COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=builder /app/dist /usr/share/nginx/html

EXPOSE 8080

HEALTHCHECK --interval=30s --timeout=5s --start-period=5s --retries=3 \
    CMD ["wget", "-q", "-O", "/dev/null", "http://127.0.0.1:8080/healthz"]

# The base image already runs as the unprivileged nginx user (UID 101).
CMD ["nginx", "-g", "daemon off;"]
