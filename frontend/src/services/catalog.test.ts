import { describe, expect, it, vi } from "vitest";

import { getService, listServices, parseService, parseServiceList } from "@/services/catalog";
import { HttpError } from "@/services/http";
import { coreEhrService, gatewayService, serviceListFixture } from "@/test/fixtures";

const rawServiceList = {
  items: [
    {
      id: "svc-ehr-core",
      name: "Core EHR Platform",
      tier: 1,
      criticality: "critical",
      description: "Longitudinal clinical record used by every care team.",
      depends_on: [],
    },
    {
      id: "svc-integration-gateway",
      name: "Integration Gateway",
      tier: 1,
      criticality: "critical",
      description: "Mutual-TLS entry point for internal and partner interfaces.",
      depends_on: ["svc-ehr-core", "svc-identity-service"],
    },
  ],
  total: 2,
};

const rawGateway = {
  id: "svc-integration-gateway",
  name: "Integration Gateway",
  tier: 1,
  criticality: "critical",
  description: "Mutual-TLS entry point for internal and partner interfaces.",
  depends_on: ["svc-ehr-core", "svc-identity-service"],
};

function jsonResponse(body: unknown): Response {
  return {
    ok: true,
    status: 200,
    json: () => Promise.resolve(body),
  } as unknown as Response;
}

describe("parseService", () => {
  it("accepts the backend contract", () => {
    expect(parseService(coreEhrService)).toEqual(coreEhrService);
  });

  it("rejects non-record payloads", () => {
    expect(parseService(null)).toBeNull();
    expect(parseService([])).toBeNull();
    expect(parseService("svc-ehr-core")).toBeNull();
  });

  it("rejects missing or invalid fields", () => {
    expect(parseService({ ...coreEhrService, id: "" })).toBeNull();
    expect(parseService({ ...coreEhrService, name: "  " })).toBeNull();
    expect(parseService({ ...coreEhrService, description: "" })).toBeNull();
    expect(parseService({ ...coreEhrService, criticality: "urgent" })).toBeNull();
    expect(parseService({ ...coreEhrService, dependsOn: ["ok", 2] })).toBeNull();
  });

  it("rejects tiers outside the supported range", () => {
    expect(parseService({ ...coreEhrService, tier: 0 })).toBeNull();
    expect(parseService({ ...coreEhrService, tier: 4 })).toBeNull();
    expect(parseService({ ...coreEhrService, tier: 1.5 })).toBeNull();
    expect(parseService({ ...coreEhrService, tier: "1" })).toBeNull();
  });
});

describe("parseServiceList", () => {
  it("accepts a consistent list", () => {
    expect(parseServiceList(serviceListFixture)).toEqual(serviceListFixture);
  });

  it("rejects malformed envelopes", () => {
    expect(parseServiceList(null)).toBeNull();
    expect(parseServiceList({ items: {}, total: 1 })).toBeNull();
    expect(parseServiceList({ items: [], total: -1 })).toBeNull();
  });

  it("rejects invalid items and count mismatches", () => {
    expect(parseServiceList({ items: [{ id: "broken" }], total: 1 })).toBeNull();
    expect(parseServiceList({ items: serviceListFixture.items, total: 3 })).toBeNull();
  });
});

describe("service API calls", () => {
  it("lists services through the versioned endpoint", async () => {
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue(jsonResponse(rawServiceList)));

    await expect(listServices()).resolves.toEqual(serviceListFixture);
  });

  it("throws for a list outside the contract", async () => {
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue(jsonResponse({ items: [], total: 1 })));

    await expect(listServices()).rejects.toBeInstanceOf(HttpError);
  });

  it("gets one service", async () => {
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue(jsonResponse(rawGateway)));

    await expect(getService("svc-integration-gateway")).resolves.toEqual(gatewayService);
  });

  it("escapes the service identifier and rejects invalid responses", async () => {
    const fetchMock = vi.fn().mockResolvedValue(jsonResponse({ id: "" }));
    vi.stubGlobal("fetch", fetchMock);

    await expect(getService("svc with space")).rejects.toBeInstanceOf(HttpError);
    expect(fetchMock).toHaveBeenCalledWith(
      "http://localhost:8000/api/v1/services/svc%20with%20space",
      expect.objectContaining({ method: "GET" }),
    );
  });
});
