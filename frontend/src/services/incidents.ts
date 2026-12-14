import { HttpError, getJson } from "@/services/http";
import {
  camelizeKeys,
  isInteger,
  isNonEmptyString,
  isOneOf,
  isRecord,
  isStringArray,
} from "@/services/parsing";
import { parseService } from "@/services/catalog";
import type { Service } from "@/types/catalog";
import type {
  Evidence,
  EvidenceKind,
  EvidenceSource,
  IncidentDetail,
  IncidentFilters,
  IncidentListResponse,
  IncidentStatus,
  IncidentSummary,
  Severity,
} from "@/types/incidents";

const SEVERITIES: readonly Severity[] = ["critical", "high", "medium", "low"];
const STATUSES: readonly IncidentStatus[] = ["open", "investigating", "mitigated", "resolved"];
const SOURCES: readonly EvidenceSource[] = ["logs", "metrics", "changes", "health"];
const KINDS: readonly EvidenceKind[] = ["change", "symptom", "metric", "probe"];

export function parseEvidence(payload: unknown): Evidence | null {
  if (!isRecord(payload)) {
    return null;
  }

  const { id, observedAt, source, kind, summary, detail, confidence } = payload;

  if (
    !isNonEmptyString(id) ||
    !isNonEmptyString(observedAt) ||
    !isOneOf(source, SOURCES) ||
    !isOneOf(kind, KINDS) ||
    !isNonEmptyString(summary) ||
    !isNonEmptyString(detail) ||
    typeof confidence !== "number" ||
    !Number.isFinite(confidence) ||
    confidence < 0 ||
    confidence > 1
  ) {
    return null;
  }

  return { id, observedAt, source, kind, summary, detail, confidence };
}

export function parseIncidentSummary(payload: unknown): IncidentSummary | null {
  if (!isRecord(payload)) {
    return null;
  }

  const {
    id,
    code,
    title,
    summary,
    severity,
    status,
    startedAt,
    detectedAt,
    owner,
    affectedServiceIds,
    evidenceCount,
  } = payload;

  if (
    !isNonEmptyString(id) ||
    !isNonEmptyString(code) ||
    !isNonEmptyString(title) ||
    !isNonEmptyString(summary) ||
    !isOneOf(severity, SEVERITIES) ||
    !isOneOf(status, STATUSES) ||
    !isNonEmptyString(startedAt) ||
    !isNonEmptyString(detectedAt) ||
    !isNonEmptyString(owner) ||
    !isStringArray(affectedServiceIds) ||
    !isInteger(evidenceCount, 0)
  ) {
    return null;
  }

  return {
    id,
    code,
    title,
    summary,
    severity,
    status,
    startedAt,
    detectedAt,
    owner,
    affectedServiceIds,
    evidenceCount,
  };
}

export function parseIncidentList(payload: unknown): IncidentListResponse | null {
  if (
    !isRecord(payload) ||
    !Array.isArray(payload.items) ||
    !isInteger(payload.total, 0) ||
    !isInteger(payload.limit, 1) ||
    !isInteger(payload.offset, 0)
  ) {
    return null;
  }

  const items: IncidentSummary[] = [];
  for (const item of payload.items) {
    const incident = parseIncidentSummary(item);
    if (!incident) {
      return null;
    }
    items.push(incident);
  }

  if (items.length > payload.limit || items.length > payload.total) {
    return null;
  }

  return {
    items,
    total: payload.total,
    limit: payload.limit,
    offset: payload.offset,
  };
}

export function parseIncidentDetail(payload: unknown): IncidentDetail | null {
  if (!isRecord(payload)) {
    return null;
  }

  const summary = parseIncidentSummary(payload);
  if (!summary) {
    return null;
  }

  const { affectedServices, evidence } = payload;
  if (!Array.isArray(affectedServices) || !Array.isArray(evidence)) {
    return null;
  }

  const services: Service[] = [];
  for (const item of affectedServices) {
    const service = parseService(item);
    if (!service) {
      return null;
    }
    services.push(service);
  }

  const timeline: Evidence[] = [];
  for (const item of evidence) {
    const record = parseEvidence(item);
    if (!record) {
      return null;
    }
    timeline.push(record);
  }

  if (timeline.length !== summary.evidenceCount) {
    return null;
  }

  return { ...summary, affectedServices: services, evidence: timeline };
}

export function buildIncidentsPath(filters: IncidentFilters): string {
  const params = new URLSearchParams();

  if (filters.severity) {
    params.set("severity", filters.severity);
  }
  if (filters.status) {
    params.set("status", filters.status);
  }
  if (filters.search?.trim()) {
    params.set("search", filters.search.trim());
  }
  params.set("limit", String(filters.limit));
  params.set("offset", String(filters.offset));

  return `/api/v1/incidents?${params.toString()}`;
}

export async function listIncidents(
  filters: IncidentFilters,
  signal?: AbortSignal,
): Promise<IncidentListResponse> {
  const parsed = parseIncidentList(
    camelizeKeys(await getJson(buildIncidentsPath(filters), signal)),
  );
  if (!parsed) {
    throw new HttpError("invalid_response");
  }
  return parsed;
}

export async function getIncident(
  incidentId: string,
  signal?: AbortSignal,
): Promise<IncidentDetail> {
  const path = `/api/v1/incidents/${encodeURIComponent(incidentId)}`;
  const parsed = parseIncidentDetail(camelizeKeys(await getJson(path, signal)));
  if (!parsed) {
    throw new HttpError("invalid_response");
  }
  return parsed;
}
