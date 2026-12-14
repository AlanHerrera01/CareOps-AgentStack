import { describe, expect, it, vi } from "vitest";

import {
  HealthCheckError,
  getHealth,
  getHealthEndpoint,
  parseHealthResponse,
} from "@/services/health";

function jsonResponse(body: unknown): Response {
  return {
    ok: true,
    status: 200,
    json: () => Promise.resolve(body),
  } as unknown as Response;
}

describe("parseHealthResponse", () => {
  it("accepts the exact backend contract", () => {
    expect(
      parseHealthResponse({ status: "healthy", service: "careops-api", version: "0.1.0" }),
    ).toEqual({ status: "healthy", service: "careops-api", version: "0.1.0" });
  });

  it("rejects a non-healthy status", () => {
    expect(
      parseHealthResponse({ status: "ok", service: "careops-api", version: "0.1.0" }),
    ).toBeNull();
  });

  it("rejects non-object payloads", () => {
    expect(parseHealthResponse("healthy")).toBeNull();
    expect(parseHealthResponse(null)).toBeNull();
  });

  it("rejects missing or non-string fields", () => {
    expect(parseHealthResponse({ status: "healthy", service: 1, version: "0.1.0" })).toBeNull();
    expect(parseHealthResponse({ status: "healthy", service: "careops-api" })).toBeNull();
  });

  it("rejects blank fields", () => {
    expect(parseHealthResponse({ status: "healthy", service: "  ", version: "0.1.0" })).toBeNull();
  });
});

describe("getHealth", () => {
  it("returns the validated health payload", async () => {
    vi.stubGlobal(
      "fetch",
      vi
        .fn()
        .mockResolvedValue(
          jsonResponse({ status: "healthy", service: "careops-api", version: "0.1.0" }),
        ),
    );

    await expect(getHealth()).resolves.toEqual({
      status: "healthy",
      service: "careops-api",
      version: "0.1.0",
    });
  });

  it("throws HealthCheckError for a payload outside the contract", async () => {
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue(jsonResponse({ status: "degraded" })));

    await expect(getHealth()).rejects.toBeInstanceOf(HealthCheckError);
  });
});

describe("getHealthEndpoint", () => {
  it("resolves the default versioned health endpoint", () => {
    expect(getHealthEndpoint()).toBe("http://localhost:8000/api/v1/health");
  });
});
