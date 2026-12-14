import type { HealthCheckFailureReason, HealthResponse } from "@/types/health";

const DEFAULT_API_BASE_URL = "http://localhost:8000";

export class HealthCheckError extends Error {
  readonly reason: HealthCheckFailureReason;

  constructor(reason: HealthCheckFailureReason) {
    super(`Health check failed: ${reason}`);
    this.name = "HealthCheckError";
    this.reason = reason;
  }
}

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === "object" && value !== null;
}

function parseHealthResponse(payload: unknown): HealthResponse | null {
  if (!isRecord(payload) || payload.status !== "ok") {
    return null;
  }

  const { service, version, environment } = payload;

  if (
    typeof service !== "string" ||
    typeof version !== "string" ||
    typeof environment !== "string"
  ) {
    return null;
  }

  return { status: "ok", service, version, environment };
}

export function getApiBaseUrl(): string {
  const configuredBaseUrl = import.meta.env.VITE_API_BASE_URL?.trim();

  // When built for same-origin proxy (AWS/Compose), use the current origin.
  if (configuredBaseUrl === "/api/v1" || configuredBaseUrl === "/") {
    return window.location.origin;
  }

  // When VITE_API_BASE_URL is explicitly set to empty string, treat as "not configured"
  // and fall back to same-origin in production-like builds (avoids accidental localhost).
  if (configuredBaseUrl === "") {
    if (import.meta.env.PROD) return window.location.origin;
    return DEFAULT_API_BASE_URL;
  }

  if (!configuredBaseUrl) {
    // In production builds prefer same-origin (typical behind Nginx/ALB on AWS).
    if (import.meta.env.PROD) return window.location.origin;
    return DEFAULT_API_BASE_URL;
  }

  try {
    const url = new URL(configuredBaseUrl);

    if (url.protocol !== "http:" && url.protocol !== "https:") {
      return DEFAULT_API_BASE_URL;
    }

    return url
      .toString()
      .replace(/\/+$/, "")
      .replace(/\/api\/v1$/, "");
  } catch {
    return DEFAULT_API_BASE_URL;
  }
}

export async function getHealth(signal?: AbortSignal): Promise<HealthResponse> {
  let response: Response;

  try {
    response = await fetch(`${getApiBaseUrl()}/api/v1/health`, {
      method: "GET",
      headers: { Accept: "application/json" },
      signal,
    });
  } catch (error) {
    if (signal?.aborted) {
      throw error;
    }

    throw new HealthCheckError("network");
  }

  if (!response.ok) {
    throw new HealthCheckError("unexpected_status");
  }

  let payload: unknown;

  try {
    payload = await response.json();
  } catch {
    throw new HealthCheckError("invalid_response");
  }

  const health = parseHealthResponse(payload);

  if (!health) {
    throw new HealthCheckError("invalid_response");
  }

  return health;
}

export function getHealthEndpoint(): string {
  return `${getApiBaseUrl()}/api/v1/health`;
}
