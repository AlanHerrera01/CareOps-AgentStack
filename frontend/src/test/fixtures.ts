import type { Service, ServiceListResponse } from "@/types/catalog";
import type {
  Evidence,
  IncidentDetail,
  IncidentListResponse,
  IncidentSummary,
} from "@/types/incidents";

export const coreEhrService: Service = {
  id: "svc-ehr-core",
  name: "Core EHR Platform",
  tier: 1,
  criticality: "critical",
  description: "Longitudinal clinical record used by every care team.",
  dependsOn: [],
};

export const gatewayService: Service = {
  id: "svc-integration-gateway",
  name: "Integration Gateway",
  tier: 1,
  criticality: "critical",
  description: "Mutual-TLS entry point for internal and partner interfaces.",
  dependsOn: ["svc-ehr-core", "svc-identity-service"],
};

export const serviceListFixture: ServiceListResponse = {
  items: [coreEhrService, gatewayService],
  total: 2,
};

export const incidentSummaryFixture: IncidentSummary = {
  id: "inc-2026-0001",
  code: "INC-2026-0001",
  title: "Medication order queue growth after gateway certificate rotation",
  summary: "The integration gateway rejected connector handshakes after a trust bundle rotation.",
  severity: "critical",
  status: "investigating",
  startedAt: "2026-02-11T08:12:00Z",
  detectedAt: "2026-02-11T08:18:00Z",
  owner: "Integration On-Call",
  affectedServiceIds: ["svc-integration-gateway", "svc-order-connector"],
  evidenceCount: 2,
};

export const secondIncidentSummaryFixture: IncidentSummary = {
  id: "inc-2026-0002",
  code: "INC-2026-0002",
  title: "Laboratory result delays after identity token expiry",
  summary: "A signing key rotation without overlap rejected laboratory result calls.",
  severity: "high",
  status: "mitigated",
  startedAt: "2026-02-09T09:40:00Z",
  detectedAt: "2026-02-09T09:47:00Z",
  owner: "Identity Platform",
  affectedServiceIds: ["svc-identity-service"],
  evidenceCount: 1,
};

export const evidenceFixture: Evidence = {
  id: "ev-2026-0001-01",
  observedAt: "2026-02-11T08:04:00Z",
  source: "changes",
  kind: "change",
  summary: "Certificate rotation applied to the integration gateway",
  detail: "Change CHG-4471 replaced the gateway trust bundle with a new issuer.",
  confidence: 0.95,
};

export const secondEvidenceFixture: Evidence = {
  id: "ev-2026-0001-02",
  observedAt: "2026-02-11T08:14:00Z",
  source: "logs",
  kind: "symptom",
  summary: "TLS handshake failures on the order connector",
  detail: "42 x509 errors were recorded in five minutes.",
  confidence: 0.8,
};

export const incidentListFixture: IncidentListResponse = {
  items: [incidentSummaryFixture, secondIncidentSummaryFixture],
  total: 2,
  limit: 6,
  offset: 0,
};

export const incidentDetailFixture: IncidentDetail = {
  ...incidentSummaryFixture,
  affectedServices: [gatewayService],
  evidence: [evidenceFixture, secondEvidenceFixture],
};
