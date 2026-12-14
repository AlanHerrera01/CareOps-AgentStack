import { useTranslation } from "react-i18next";

import { Badge } from "@/components/ui/badge";
import {
  CRITICALITY_VARIANTS,
  INCIDENT_STATUS_VARIANTS,
  SEVERITY_VARIANTS,
} from "@/lib/badge-variants";
import type { Criticality } from "@/types/catalog";
import type { EvidenceKind, EvidenceSource, IncidentStatus, Severity } from "@/types/incidents";

export function SeverityBadge({ severity }: { severity: Severity }) {
  const { t } = useTranslation();
  return <Badge variant={SEVERITY_VARIANTS[severity]}>{t(`severity.${severity}`)}</Badge>;
}

export function CriticalityBadge({ criticality }: { criticality: Criticality }) {
  const { t } = useTranslation();
  return (
    <Badge variant={CRITICALITY_VARIANTS[criticality]}>{t(`criticality.${criticality}`)}</Badge>
  );
}

export function IncidentStatusBadge({ status }: { status: IncidentStatus }) {
  const { t } = useTranslation();
  return <Badge variant={INCIDENT_STATUS_VARIANTS[status]}>{t(`incidentStatus.${status}`)}</Badge>;
}

export function EvidenceSourceBadge({ source }: { source: EvidenceSource }) {
  const { t } = useTranslation();
  return <Badge variant="outline">{t(`evidenceSource.${source}`)}</Badge>;
}

export function EvidenceKindBadge({ kind }: { kind: EvidenceKind }) {
  const { t } = useTranslation();
  return <Badge variant="agent">{t(`evidenceKind.${kind}`)}</Badge>;
}
