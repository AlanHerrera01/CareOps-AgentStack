export type HttpFailureReason = "network" | "unexpected_status" | "invalid_response";

const DEV_API_BASE_URL = "http://localhost:8000";

export class HttpError extends Error {
  readonly reason: HttpFailureReason;
  readonly status?: number;

  constructor(reason: HttpFailureReason, status?: number) {
    super(`HTTP request failed: ${reason}`);
    this.name = "HttpError";
    this.reason = reason;
    this.status = status;
  }
}

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === "object" && value !== null;
}

export function getApiBaseUrl(): string {
  const configured = import.meta.env.VITE_API_BASE_URL;

  if (configured === undefined) {
    return DEV_API_BASE_URL;
  }

  const trimmed = configured.trim();
  if (trimmed === "") {
    return "";
  }

  let parsed: URL;
  try {
    parsed = new URL(trimmed);
  } catch {
    throw new Error("VITE_API_BASE_URL is not a valid URL.");
  }

  if (parsed.protocol !== "http:" && parsed.protocol !== "https:") {
    throw new Error("VITE_API_BASE_URL must use http or https.");
  }

  return parsed.toString().replace(/\/+$/, "");
}

export function buildApiUrl(path: string): string {
  const base = getApiBaseUrl();
  const normalizedPath = path.startsWith("/") ? path : `/${path}`;
  return `${base}${normalizedPath}`;
}

export async function getJson(path: string, signal?: AbortSignal): Promise<unknown> {
  let response: Response;

  try {
    response = await fetch(buildApiUrl(path), {
      method: "GET",
      headers: { Accept: "application/json" },
      signal,
    });
  } catch (error) {
    if (signal?.aborted) {
      throw error;
    }
    throw new HttpError("network");
  }

  if (!response.ok) {
    throw new HttpError("unexpected_status", response.status);
  }

  try {
    const payload: unknown = await response.json();
    if (!isRecord(payload) && !Array.isArray(payload)) {
      throw new HttpError("invalid_response");
    }
    return payload;
  } catch (error) {
    if (error instanceof HttpError) {
      throw error;
    }
    throw new HttpError("invalid_response");
  }
}
