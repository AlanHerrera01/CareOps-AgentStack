import type { Criticality } from "@/types/catalog";
import type { IncidentStatus, Severity } from "@/types/incidents";

export type StatusBadgeVariant = "default" | "critical" | "warning" | "success" | "outline";

export const SEVERITY_VARIANTS: Record<Severity, StatusBadgeVariant> = {
  critical: "critical",
  high: "warning",
  medium: "default",
  low: "outline",
};

export const CRITICALITY_VARIANTS: Record<Criticality, StatusBadgeVariant> = {
  critical: "critical",
  high: "warning",
  medium: "default",
  low: "outline",
};

export const INCIDENT_STATUS_VARIANTS: Record<IncidentStatus, StatusBadgeVariant> = {
  open: "critical",
  investigating: "warning",
  mitigated: "default",
  resolved: "success",
};
