import { HttpError, buildApiUrl, getJson } from "@/services/http";
import type { HealthResponse } from "@/types/health";

export class HealthCheckError extends HttpError {
  constructor(reason: "invalid_response") {
    super(reason);
    this.name = "HealthCheckError";
  }
}

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === "object" && value !== null;
}

export function parseHealthResponse(payload: unknown): HealthResponse | null {
  if (!isRecord(payload) || payload.status !== "healthy") {
    return null;
  }

  const { service, version } = payload;

  if (typeof service !== "string" || typeof version !== "string") {
    return null;
  }

  if (service.trim() === "" || version.trim() === "") {
    return null;
  }

  return { status: "healthy", service, version };
}

export async function getHealth(signal?: AbortSignal): Promise<HealthResponse> {
  const payload = await getJson("/api/v1/health", signal);
  const health = parseHealthResponse(payload);

  if (!health) {
    throw new HealthCheckError("invalid_response");
  }

  return health;
}

export function getHealthEndpoint(): string {
  return buildApiUrl("/api/v1/health");
}
