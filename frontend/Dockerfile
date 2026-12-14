# syntax=docker/dockerfile:1.7

FROM node:24-alpine AS build

WORKDIR /app

# Optional corporate/root CA for build-time package downloads behind TLS
# inspection. Empty by default.
ARG EXTRA_CA_PEM=""
ENV NODE_EXTRA_CA_CERTS=/etc/ssl/certs/ca-certificates.crt
RUN printenv EXTRA_CA_PEM > /tmp/extra-ca.pem 2>/dev/null || true; \
    if [ -s /tmp/extra-ca.pem ]; then \
        cat /tmp/extra-ca.pem >> /etc/ssl/certs/ca-certificates.crt; \
    fi; \
    rm -f /tmp/extra-ca.pem

COPY package.json package-lock.json ./
RUN npm ci

COPY . .

ARG VITE_API_BASE_URL=""
ENV VITE_API_BASE_URL=$VITE_API_BASE_URL

RUN npm run build

FROM nginxinc/nginx-unprivileged:1.29.8-alpine AS runtime

COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /app/dist /usr/share/nginx/html

EXPOSE 8080

HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
    CMD ["wget", "-qO-", "http://127.0.0.1:8080/healthz"]

CMD ["nginx", "-g", "daemon off;"]
