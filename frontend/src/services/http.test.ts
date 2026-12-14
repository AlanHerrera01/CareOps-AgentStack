import { describe, expect, it, vi } from "vitest";

import { HttpError, buildApiUrl, getApiBaseUrl, getJson } from "@/services/http";

function jsonResponse(body: unknown, init?: { ok?: boolean; status?: number }): Response {
  return {
    ok: init?.ok ?? true,
    status: init?.status ?? 200,
    json: () => Promise.resolve(body),
  } as unknown as Response;
}

describe("getApiBaseUrl", () => {
  it("falls back to the local development API", () => {
    expect(getApiBaseUrl()).toBe("http://localhost:8000");
  });

  it("returns an empty base for same-origin deployments", () => {
    vi.stubEnv("VITE_API_BASE_URL", "   ");

    expect(getApiBaseUrl()).toBe("");
  });

  it("normalizes a valid URL and strips trailing slashes", () => {
    vi.stubEnv("VITE_API_BASE_URL", "https://api.careops.example///");

    expect(getApiBaseUrl()).toBe("https://api.careops.example");
  });

  it("rejects an invalid URL", () => {
    vi.stubEnv("VITE_API_BASE_URL", "not a url");

    expect(() => getApiBaseUrl()).toThrow("VITE_API_BASE_URL is not a valid URL.");
  });

  it("rejects non-http protocols", () => {
    vi.stubEnv("VITE_API_BASE_URL", "ftp://careops.example");

    expect(() => getApiBaseUrl()).toThrow("VITE_API_BASE_URL must use http or https.");
  });
});

describe("buildApiUrl", () => {
  it("joins the base and a path with a leading slash", () => {
    vi.stubEnv("VITE_API_BASE_URL", "https://api.careops.example");

    expect(buildApiUrl("api/v1/health")).toBe("https://api.careops.example/api/v1/health");
  });
});

describe("getJson", () => {
  it("returns the decoded payload on success", async () => {
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue(jsonResponse({ ok: true })));

    await expect(getJson("/api/v1/health")).resolves.toEqual({ ok: true });
  });

  it("throws unexpected_status for a non-ok response", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue(jsonResponse({ error: "boom" }, { ok: false, status: 500 })),
    );

    await expect(getJson("/api/v1/health")).rejects.toMatchObject({
      reason: "unexpected_status",
      status: 500,
    });
  });

  it("throws a network error when fetch fails", async () => {
    vi.stubGlobal("fetch", vi.fn().mockRejectedValue(new TypeError("failed to fetch")));

    await expect(getJson("/api/v1/health")).rejects.toBeInstanceOf(HttpError);
    await expect(getJson("/api/v1/health")).rejects.toMatchObject({ reason: "network" });
  });

  it("rethrows the original error when the request was aborted", async () => {
    const controller = new AbortController();
    controller.abort();
    const abortedError = new DOMException("aborted", "AbortError");
    vi.stubGlobal("fetch", vi.fn().mockRejectedValue(abortedError));

    await expect(getJson("/api/v1/health", controller.signal)).rejects.toBe(abortedError);
  });

  it("throws invalid_response when the body is not JSON", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue({
        ok: true,
        status: 200,
        json: () => Promise.reject(new SyntaxError("bad json")),
      }),
    );

    await expect(getJson("/api/v1/health")).rejects.toMatchObject({
      reason: "invalid_response",
    });
  });

  it("throws invalid_response when the JSON payload is a primitive", async () => {
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue(jsonResponse(42)));

    await expect(getJson("/api/v1/health")).rejects.toMatchObject({
      reason: "invalid_response",
    });
  });
});
