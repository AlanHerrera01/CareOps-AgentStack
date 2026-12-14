import type { Service } from "@/types/catalog";

export type Severity = "critical" | "high" | "medium" | "low";
export type IncidentStatus = "open" | "investigating" | "mitigated" | "resolved";
export type EvidenceSource = "logs" | "metrics" | "changes" | "health";
export type EvidenceKind = "change" | "symptom" | "metric" | "probe";

export interface Evidence {
  id: string;
  observedAt: string;
  source: EvidenceSource;
  kind: EvidenceKind;
  summary: string;
  detail: string;
  confidence: number;
}

export interface IncidentSummary {
  id: string;
  code: string;
  title: string;
  summary: string;
  severity: Severity;
  status: IncidentStatus;
  startedAt: string;
  detectedAt: string;
  owner: string;
  affectedServiceIds: string[];
  evidenceCount: number;
}

export interface IncidentDetail extends IncidentSummary {
  affectedServices: Service[];
  evidence: Evidence[];
}

export interface IncidentListResponse {
  items: IncidentSummary[];
  total: number;
  limit: number;
  offset: number;
}

export interface IncidentFilters {
  severity?: Severity;
  status?: IncidentStatus;
  search?: string;
  limit: number;
  offset: number;
}
