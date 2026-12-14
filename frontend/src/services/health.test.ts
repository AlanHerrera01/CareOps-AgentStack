import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { getApiBaseUrl, getHealth, getHealthEndpoint, HealthCheckError } from "@/services/health";

const VALID_HEALTH_PAYLOAD = {
  status: "ok",
  service: "CareOps AI",
  version: "0.1.0",
  environment: "development",
} as const;

function jsonResponse(payload: unknown, status = 200): Response {
  return new Response(JSON.stringify(payload), {
    status,
    headers: { "Content-Type": "application/json" },
  });
}

describe("getHealth", () => {
  const fetchMock = vi.fn<typeof fetch>();

  beforeEach(() => {
    vi.stubGlobal("fetch", fetchMock);
  });

  afterEach(() => {
    vi.unstubAllGlobals();
    vi.unstubAllEnvs();
  });

  it("returns the parsed health payload", async () => {
    fetchMock.mockResolvedValue(jsonResponse(VALID_HEALTH_PAYLOAD));

    await expect(getHealth()).resolves.toEqual(VALID_HEALTH_PAYLOAD);
    expect(fetchMock).toHaveBeenCalledWith("http://localhost:8000/api/v1/health", {
      method: "GET",
      headers: { Accept: "application/json" },
      signal: undefined,
    });
  });

  it("rejects with invalid_response when the contract does not match", async () => {
    fetchMock.mockResolvedValue(jsonResponse({ status: "ok", service: "CareOps AI" }));

    await expect(getHealth()).rejects.toMatchObject({
      reason: "invalid_response",
    });
  });

  it("rejects with invalid_response when the body is not JSON", async () => {
    fetchMock.mockResolvedValue(new Response("<html>oops</html>", { status: 200 }));

    await expect(getHealth()).rejects.toMatchObject({
      reason: "invalid_response",
    });
  });

  it("rejects with unexpected_status when the API fails", async () => {
    fetchMock.mockResolvedValue(jsonResponse({ detail: "boom" }, 503));

    await expect(getHealth()).rejects.toMatchObject({
      reason: "unexpected_status",
    });
  });

  it("rejects with network when fetch fails", async () => {
    fetchMock.mockRejectedValue(new TypeError("Failed to fetch"));

    await expect(getHealth()).rejects.toMatchObject({
      reason: "network",
    });
  });

  it("propagates abort errors instead of mapping them to network", async () => {
    const abortError = new DOMException("The operation was aborted.", "AbortError");
    const controller = new AbortController();
    controller.abort();

    fetchMock.mockRejectedValue(abortError);

    await expect(getHealth(controller.signal)).rejects.toBe(abortError);
  });

  it("creates HealthCheckError instances with the failure reason", () => {
    const error = new HealthCheckError("network");

    expect(error).toBeInstanceOf(Error);
    expect(error.name).toBe("HealthCheckError");
    expect(error.reason).toBe("network");
  });
});

describe("getApiBaseUrl", () => {
  afterEach(() => {
    vi.unstubAllEnvs();
  });

  it("falls back to the default base URL when unset", () => {
    expect(getApiBaseUrl()).toBe("http://localhost:8000");
    expect(getHealthEndpoint()).toBe("http://localhost:8000/api/v1/health");
  });

  it("normalizes a configured base URL", () => {
    vi.stubEnv("VITE_API_BASE_URL", "  https://api.careops.test/v1/  ");

    expect(getApiBaseUrl()).toBe("https://api.careops.test/v1");
  });

  it("rejects unparsable or non-HTTP values", () => {
    vi.stubEnv("VITE_API_BASE_URL", "not a url");
    expect(getApiBaseUrl()).toBe("http://localhost:8000");

    vi.stubEnv("VITE_API_BASE_URL", "javascript:alert(1)");
    expect(getApiBaseUrl()).toBe("http://localhost:8000");
  });
});
