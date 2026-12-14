import { Activity, ArrowLeft, Info, SearchX } from "lucide-react";
import { useTranslation } from "react-i18next";
import { Link, useParams } from "react-router-dom";

import { EmptyState, ErrorState, LoadingState } from "@/components/feedback";
import {
  CriticalityBadge,
  EvidenceKindBadge,
  EvidenceSourceBadge,
  IncidentStatusBadge,
  SeverityBadge,
} from "@/components/incident-badges";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { useIncident } from "@/hooks/use-incident";
import { formatConfidence, formatDateTime } from "@/lib/format";
import { HttpError } from "@/services/http";
import type { IncidentDetail } from "@/types/incidents";

export function IncidentDetailPage() {
  const { t } = useTranslation();
  const { incidentId = "" } = useParams();
  const incidentQuery = useIncident(incidentId);

  const isNotFound =
    incidentQuery.isError &&
    incidentQuery.error instanceof HttpError &&
    incidentQuery.error.status === 404;

  return (
    <main id="main-content" className="flex-1">
      <div className="border-border bg-card border-b">
        <div className="mx-auto w-full max-w-6xl px-4 py-4 sm:px-6">
          <Link
            to="/incidents"
            className="text-muted-foreground hover:text-foreground inline-flex items-center gap-2 text-sm font-medium transition-colors"
          >
            <ArrowLeft className="size-4" aria-hidden="true" />
            {t("incidents.detail.back")}
          </Link>
        </div>
      </div>

      <div className="mx-auto w-full max-w-6xl px-4 py-8 sm:px-6">
        {incidentQuery.isPending ? <LoadingState message={t("incidents.detail.loading")} /> : null}

        {isNotFound ? <IncidentNotFound /> : null}

        {incidentQuery.isError && !isNotFound ? (
          <ErrorState
            message={t("incidents.detail.error")}
            retryLabel={t("incidents.detail.retry")}
            onRetry={() => {
              void incidentQuery.refetch();
            }}
          />
        ) : null}

        {incidentQuery.data ? <IncidentDetailContent incident={incidentQuery.data} /> : null}
      </div>
    </main>
  );
}

function IncidentNotFound() {
  const { t } = useTranslation();

  return (
    <Card className="border-dashed">
      <CardContent className="flex flex-col items-center gap-4 py-12 text-center">
        <span className="bg-muted text-muted-foreground flex size-12 items-center justify-center rounded-full">
          <SearchX className="size-6" aria-hidden="true" />
        </span>
        <div className="space-y-1">
          <h1 className="text-xl font-semibold">{t("incidents.detail.notFoundTitle")}</h1>
          <p className="text-muted-foreground text-sm">
            {t("incidents.detail.notFoundDescription")}
          </p>
        </div>
        <Button asChild variant="outline" size="sm">
          <Link to="/incidents">{t("incidents.detail.back")}</Link>
        </Button>
      </CardContent>
    </Card>
  );
}

function IncidentDetailContent({ incident }: { incident: IncidentDetail }) {
  const { t, i18n } = useTranslation();
  const language = i18n.resolvedLanguage ?? i18n.language;

  return (
    <article className="space-y-8">
      <header className="space-y-3">
        <div className="flex flex-wrap items-center gap-2">
          <Badge variant="outline" className="font-mono">
            {incident.code}
          </Badge>
          <SeverityBadge severity={incident.severity} />
          <IncidentStatusBadge status={incident.status} />
        </div>
        <h1 className="text-foreground text-3xl font-semibold tracking-tight text-balance">
          {incident.title}
        </h1>
        <p className="text-muted-foreground max-w-3xl text-pretty">{incident.summary}</p>
      </header>

      <section className="grid gap-4 lg:grid-cols-2">
        <Card>
          <CardHeader className="flex-row items-center gap-2 pb-3">
            <Info className="text-primary size-4" aria-hidden="true" />
            <CardTitle className="text-base">{t("incidents.detail.overview")}</CardTitle>
          </CardHeader>
          <CardContent className="pt-0">
            <dl className="grid grid-cols-[auto,1fr] gap-x-4 gap-y-2 text-sm">
              <dt className="text-muted-foreground">{t("incidents.detail.started")}</dt>
              <dd className="font-medium">{formatDateTime(incident.startedAt, language)}</dd>
              <dt className="text-muted-foreground">{t("incidents.detail.detected")}</dt>
              <dd className="font-medium">{formatDateTime(incident.detectedAt, language)}</dd>
              <dt className="text-muted-foreground">{t("incidents.detail.owner")}</dt>
              <dd className="font-medium">{incident.owner}</dd>
              <dt className="text-muted-foreground">{t("incidents.detail.evidenceTitle")}</dt>
              <dd className="font-medium">
                {t("incidents.list.evidence", { count: incident.evidenceCount })}
              </dd>
            </dl>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex-row items-center gap-2 pb-3">
            <Activity className="text-primary size-4" aria-hidden="true" />
            <CardTitle className="text-base">{t("incidents.detail.affectedServices")}</CardTitle>
          </CardHeader>
          <CardContent className="pt-0">
            {incident.affectedServices.length === 0 ? (
              <p className="text-muted-foreground text-sm">{t("incidents.detail.noServices")}</p>
            ) : (
              <ul className="space-y-2">
                {incident.affectedServices.map((service) => (
                  <li
                    key={service.id}
                    className="border-border flex items-center justify-between gap-3 rounded-lg border p-3"
                  >
                    <div>
                      <p className="text-sm font-medium">{service.name}</p>
                      <p className="text-muted-foreground font-mono text-xs">{service.id}</p>
                    </div>
                    <div className="flex flex-wrap items-center justify-end gap-2">
                      <Badge variant="outline">{t(`services.tiers.${String(service.tier)}`)}</Badge>
                      <CriticalityBadge criticality={service.criticality} />
                    </div>
                  </li>
                ))}
              </ul>
            )}
          </CardContent>
        </Card>
      </section>

      <section className="space-y-4" aria-labelledby="evidence-title">
        <div className="space-y-1">
          <h2 id="evidence-title" className="text-xl font-semibold tracking-tight">
            {t("incidents.detail.evidenceTitle")}
          </h2>
          <p className="text-muted-foreground text-sm">{t("incidents.detail.evidenceSubtitle")}</p>
        </div>

        {incident.evidence.length === 0 ? (
          <EmptyState
            title={t("incidents.detail.noEvidence")}
            description={t("incidents.detail.evidenceSubtitle")}
          />
        ) : (
          <ol className="border-border relative space-y-4 border-l pl-5">
            {incident.evidence.map((item) => (
              <li key={item.id} className="relative">
                <span
                  className="bg-primary ring-background absolute top-5 -left-[1.45rem] size-2.5 rounded-full ring-4"
                  aria-hidden="true"
                />
                <Card>
                  <CardContent className="space-y-2 p-4">
                    <div className="flex flex-wrap items-center gap-2">
                      <time
                        dateTime={item.observedAt}
                        className="text-muted-foreground font-mono text-xs"
                      >
                        {formatDateTime(item.observedAt, language)}
                      </time>
                      <EvidenceSourceBadge source={item.source} />
                      <EvidenceKindBadge kind={item.kind} />
                    </div>
                    <p className="text-sm font-semibold">{item.summary}</p>
                    <p className="text-muted-foreground text-sm leading-relaxed">{item.detail}</p>
                    <div className="flex items-center gap-2 pt-1">
                      <span className="text-muted-foreground text-xs">
                        {t("incidents.detail.confidence")}
                      </span>
                      <div
                        role="progressbar"
                        aria-label={t("incidents.detail.confidence")}
                        aria-valuemin={0}
                        aria-valuemax={100}
                        aria-valuenow={Math.round(item.confidence * 100)}
                        className="bg-muted h-1.5 flex-1 overflow-hidden rounded-full"
                      >
                        <div
                          className="bg-primary h-full rounded-full"
                          style={{ width: formatConfidence(item.confidence) }}
                        />
                      </div>
                      <span className="text-xs font-semibold">
                        {formatConfidence(item.confidence)}
                      </span>
                    </div>
                  </CardContent>
                </Card>
              </li>
            ))}
          </ol>
        )}
      </section>
    </article>
  );
}
