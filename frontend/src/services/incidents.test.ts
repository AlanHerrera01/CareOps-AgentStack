import { describe, expect, it, vi } from "vitest";

import { HttpError } from "@/services/http";
import {
  buildIncidentsPath,
  getIncident,
  listIncidents,
  parseEvidence,
  parseIncidentDetail,
  parseIncidentList,
  parseIncidentSummary,
} from "@/services/incidents";
import {
  evidenceFixture,
  incidentDetailFixture,
  incidentListFixture,
  incidentSummaryFixture,
} from "@/test/fixtures";

const rawIncidentList = {
  items: [
    {
      id: "inc-2026-0001",
      code: "INC-2026-0001",
      title: "Medication order queue growth after gateway certificate rotation",
      summary:
        "The integration gateway rejected connector handshakes after a trust bundle rotation.",
      severity: "critical",
      status: "investigating",
      started_at: "2026-02-11T08:12:00Z",
      detected_at: "2026-02-11T08:18:00Z",
      owner: "Integration On-Call",
      affected_service_ids: ["svc-integration-gateway", "svc-order-connector"],
      evidence_count: 2,
    },
    {
      id: "inc-2026-0002",
      code: "INC-2026-0002",
      title: "Laboratory result delays after identity token expiry",
      summary: "A signing key rotation without overlap rejected laboratory result calls.",
      severity: "high",
      status: "mitigated",
      started_at: "2026-02-09T09:40:00Z",
      detected_at: "2026-02-09T09:47:00Z",
      owner: "Identity Platform",
      affected_service_ids: ["svc-identity-service"],
      evidence_count: 1,
    },
  ],
  total: 2,
  limit: 6,
  offset: 0,
};

const rawIncidentDetail = {
  ...rawIncidentList.items[0],
  affected_services: [
    {
      id: "svc-integration-gateway",
      name: "Integration Gateway",
      tier: 1,
      criticality: "critical",
      description: "Mutual-TLS entry point for internal and partner interfaces.",
      depends_on: ["svc-ehr-core", "svc-identity-service"],
    },
  ],
  evidence: [
    {
      id: "ev-2026-0001-01",
      observed_at: "2026-02-11T08:04:00Z",
      source: "changes",
      kind: "change",
      summary: "Certificate rotation applied to the integration gateway",
      detail: "Change CHG-4471 replaced the gateway trust bundle with a new issuer.",
      confidence: 0.95,
    },
    {
      id: "ev-2026-0001-02",
      observed_at: "2026-02-11T08:14:00Z",
      source: "logs",
      kind: "symptom",
      summary: "TLS handshake failures on the order connector",
      detail: "42 x509 errors were recorded in five minutes.",
      confidence: 0.8,
    },
  ],
};

function jsonResponse(body: unknown): Response {
  return {
    ok: true,
    status: 200,
    json: () => Promise.resolve(body),
  } as unknown as Response;
}

describe("parseEvidence", () => {
  it("accepts the backend contract", () => {
    expect(parseEvidence(evidenceFixture)).toEqual(evidenceFixture);
  });

  it("rejects malformed evidence", () => {
    expect(parseEvidence(null)).toBeNull();
    expect(parseEvidence({ ...evidenceFixture, id: "" })).toBeNull();
    expect(parseEvidence({ ...evidenceFixture, observedAt: "" })).toBeNull();
    expect(parseEvidence({ ...evidenceFixture, source: "manual" })).toBeNull();
    expect(parseEvidence({ ...evidenceFixture, kind: "guess" })).toBeNull();
    expect(parseEvidence({ ...evidenceFixture, summary: "" })).toBeNull();
    expect(parseEvidence({ ...evidenceFixture, detail: "" })).toBeNull();
    expect(parseEvidence({ ...evidenceFixture, confidence: "high" })).toBeNull();
  });

  it("bounds confidence to the closed unit interval", () => {
    expect(parseEvidence({ ...evidenceFixture, confidence: -0.1 })).toBeNull();
    expect(parseEvidence({ ...evidenceFixture, confidence: 1.1 })).toBeNull();
    expect(parseEvidence({ ...evidenceFixture, confidence: Number.NaN })).toBeNull();
  });
});

describe("parseIncidentSummary", () => {
  it("accepts the backend contract", () => {
    expect(parseIncidentSummary(incidentSummaryFixture)).toEqual(incidentSummaryFixture);
  });

  it("rejects malformed summaries", () => {
    expect(parseIncidentSummary(null)).toBeNull();
    expect(parseIncidentSummary({ ...incidentSummaryFixture, id: "" })).toBeNull();
    expect(parseIncidentSummary({ ...incidentSummaryFixture, code: "" })).toBeNull();
    expect(parseIncidentSummary({ ...incidentSummaryFixture, title: "" })).toBeNull();
    expect(parseIncidentSummary({ ...incidentSummaryFixture, summary: "" })).toBeNull();
    expect(parseIncidentSummary({ ...incidentSummaryFixture, severity: "urgent" })).toBeNull();
    expect(parseIncidentSummary({ ...incidentSummaryFixture, status: "paused" })).toBeNull();
    expect(parseIncidentSummary({ ...incidentSummaryFixture, startedAt: "" })).toBeNull();
    expect(parseIncidentSummary({ ...incidentSummaryFixture, detectedAt: "" })).toBeNull();
    expect(parseIncidentSummary({ ...incidentSummaryFixture, owner: "" })).toBeNull();
    expect(parseIncidentSummary({ ...incidentSummaryFixture, affectedServiceIds: [1] })).toBeNull();
    expect(parseIncidentSummary({ ...incidentSummaryFixture, evidenceCount: -1 })).toBeNull();
  });
});

describe("parseIncidentList", () => {
  it("accepts a consistent list", () => {
    expect(parseIncidentList(incidentListFixture)).toEqual(incidentListFixture);
  });

  it("rejects malformed envelopes", () => {
    expect(parseIncidentList(null)).toBeNull();
    expect(parseIncidentList({ ...incidentListFixture, items: {} })).toBeNull();
    expect(parseIncidentList({ ...incidentListFixture, total: -1 })).toBeNull();
    expect(parseIncidentList({ ...incidentListFixture, limit: 0 })).toBeNull();
    expect(parseIncidentList({ ...incidentListFixture, offset: -1 })).toBeNull();
  });

  it("rejects invalid items and impossible counts", () => {
    expect(parseIncidentList({ ...incidentListFixture, items: [{ id: "broken" }] })).toBeNull();
    expect(parseIncidentList({ ...incidentListFixture, limit: 1 })).toBeNull();
    expect(parseIncidentList({ ...incidentListFixture, total: 1 })).toBeNull();
  });
});

describe("parseIncidentDetail", () => {
  it("accepts a consistent detail", () => {
    expect(parseIncidentDetail(incidentDetailFixture)).toEqual(incidentDetailFixture);
  });

  it("rejects non-record and invalid summary payloads", () => {
    expect(parseIncidentDetail(null)).toBeNull();
    expect(parseIncidentDetail({ id: "broken" })).toBeNull();
  });

  it("rejects malformed relations", () => {
    expect(parseIncidentDetail({ ...incidentDetailFixture, affectedServices: "none" })).toBeNull();
    expect(parseIncidentDetail({ ...incidentDetailFixture, evidence: {} })).toBeNull();
    expect(
      parseIncidentDetail({ ...incidentDetailFixture, affectedServices: [{ id: "broken" }] }),
    ).toBeNull();
    expect(
      parseIncidentDetail({ ...incidentDetailFixture, evidence: [{ id: "broken" }] }),
    ).toBeNull();
  });

  it("requires the evidence count to match the timeline", () => {
    expect(parseIncidentDetail({ ...incidentDetailFixture, evidenceCount: 3 })).toBeNull();
  });
});

describe("buildIncidentsPath", () => {
  it("includes every filter and trims the search", () => {
    const path = buildIncidentsPath({
      severity: "critical",
      status: "investigating",
      search: "  gateway  ",
      limit: 6,
      offset: 12,
    });

    expect(path).toBe(
      "/api/v1/incidents?severity=critical&status=investigating&search=gateway&limit=6&offset=12",
    );
  });

  it("omits blank filters", () => {
    const path = buildIncidentsPath({ search: "   ", limit: 6, offset: 0 });

    expect(path).toBe("/api/v1/incidents?limit=6&offset=0");
  });
});

describe("incident API calls", () => {
  it("lists incidents", async () => {
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue(jsonResponse(rawIncidentList)));

    await expect(listIncidents({ limit: 6, offset: 0 })).resolves.toEqual(incidentListFixture);
  });

  it("throws for a list outside the contract", async () => {
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue(jsonResponse({ items: [] })));

    await expect(listIncidents({ limit: 6, offset: 0 })).rejects.toBeInstanceOf(HttpError);
  });

  it("gets one incident", async () => {
    const fetchMock = vi.fn().mockResolvedValue(jsonResponse(rawIncidentDetail));
    vi.stubGlobal("fetch", fetchMock);

    await expect(getIncident("inc-2026-0001")).resolves.toEqual(incidentDetailFixture);
    expect(fetchMock).toHaveBeenCalledWith(
      "http://localhost:8000/api/v1/incidents/inc-2026-0001",
      expect.objectContaining({ method: "GET" }),
    );
  });

  it("rejects an invalid detail response", async () => {
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue(jsonResponse({ id: "broken" })));

    await expect(getIncident("inc-broken")).rejects.toBeInstanceOf(HttpError);
  });
});
