import { ArrowRight, Filter, Search } from "lucide-react";
import { useState } from "react";
import { useTranslation } from "react-i18next";
import { Link } from "react-router-dom";

import { EmptyState, ErrorState, LoadingState } from "@/components/feedback";
import { IncidentStatusBadge, SeverityBadge } from "@/components/incident-badges";
import { PageHeader } from "@/components/page-header";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { useIncidents } from "@/hooks/use-incidents";
import { formatDateTime } from "@/lib/format";
import { isOneOf } from "@/services/parsing";
import type { IncidentFilters, IncidentStatus, Severity } from "@/types/incidents";

const PAGE_SIZE = 6;
const SEVERITY_OPTIONS: readonly Severity[] = ["critical", "high", "medium", "low"];
const STATUS_OPTIONS: readonly IncidentStatus[] = [
  "open",
  "investigating",
  "mitigated",
  "resolved",
];

const selectClassName =
  "border-input bg-card text-foreground focus-visible:ring-ring h-9 w-full rounded-lg border px-3 text-sm shadow-sm focus-visible:ring-2 focus-visible:outline-none";

export function IncidentsPage() {
  const { t, i18n } = useTranslation();
  const language = i18n.resolvedLanguage ?? i18n.language;
  const [severity, setSeverity] = useState<Severity | "">("");
  const [status, setStatus] = useState<IncidentStatus | "">("");
  const [searchDraft, setSearchDraft] = useState("");
  const [search, setSearch] = useState("");
  const [offset, setOffset] = useState(0);

  const filters: IncidentFilters = {
    ...(severity ? { severity } : {}),
    ...(status ? { status } : {}),
    ...(search ? { search } : {}),
    limit: PAGE_SIZE,
    offset,
  };
  const incidentsQuery = useIncidents(filters);
  const data = incidentsQuery.data;

  const resetFilters = () => {
    setSeverity("");
    setStatus("");
    setSearchDraft("");
    setSearch("");
    setOffset(0);
  };

  return (
    <main id="main-content" className="flex-1">
      <PageHeader
        eyebrow={t("nav.incidents")}
        title={t("incidents.title")}
        description={t("incidents.subtitle")}
      >
        {data ? (
          <Badge variant="outline">{t("incidents.total", { count: data.total })}</Badge>
        ) : null}
      </PageHeader>

      <div className="mx-auto w-full max-w-6xl space-y-6 px-4 py-8 sm:px-6">
        <Card>
          <CardContent className="space-y-4 p-4 sm:p-5">
            <div className="flex items-center gap-2">
              <Filter className="text-muted-foreground size-4" aria-hidden="true" />
              <h2 className="text-sm font-semibold">{t("incidents.filters.label")}</h2>
            </div>
            <div className="grid gap-4 md:grid-cols-[1fr,1fr,2fr]">
              <div className="space-y-1.5">
                <label
                  htmlFor="incident-severity"
                  className="text-muted-foreground text-xs font-medium"
                >
                  {t("incidents.filters.severity")}
                </label>
                <select
                  id="incident-severity"
                  className={selectClassName}
                  value={severity}
                  onChange={(event) => {
                    const next = event.target.value;
                    setSeverity(isOneOf(next, SEVERITY_OPTIONS) ? next : "");
                    setOffset(0);
                  }}
                >
                  <option value="">{t("incidents.filters.allSeverities")}</option>
                  {SEVERITY_OPTIONS.map((option) => (
                    <option key={option} value={option}>
                      {t(`severity.${option}`)}
                    </option>
                  ))}
                </select>
              </div>

              <div className="space-y-1.5">
                <label
                  htmlFor="incident-status"
                  className="text-muted-foreground text-xs font-medium"
                >
                  {t("incidents.filters.status")}
                </label>
                <select
                  id="incident-status"
                  className={selectClassName}
                  value={status}
                  onChange={(event) => {
                    const next = event.target.value;
                    setStatus(isOneOf(next, STATUS_OPTIONS) ? next : "");
                    setOffset(0);
                  }}
                >
                  <option value="">{t("incidents.filters.allStatuses")}</option>
                  {STATUS_OPTIONS.map((option) => (
                    <option key={option} value={option}>
                      {t(`incidentStatus.${option}`)}
                    </option>
                  ))}
                </select>
              </div>

              <form
                className="space-y-1.5"
                onSubmit={(event) => {
                  event.preventDefault();
                  setSearch(searchDraft.trim());
                  setOffset(0);
                }}
              >
                <label
                  htmlFor="incident-search"
                  className="text-muted-foreground text-xs font-medium"
                >
                  {t("incidents.filters.search")}
                </label>
                <div className="flex gap-2">
                  <div className="relative flex-1">
                    <Search
                      className="text-muted-foreground pointer-events-none absolute top-1/2 left-3 size-4 -translate-y-1/2"
                      aria-hidden="true"
                    />
                    <input
                      id="incident-search"
                      type="search"
                      value={searchDraft}
                      maxLength={80}
                      placeholder={t("incidents.filters.searchPlaceholder")}
                      onChange={(event) => {
                        setSearchDraft(event.target.value);
                      }}
                      className="border-input bg-card text-foreground focus-visible:ring-ring h-9 w-full rounded-lg border pr-3 pl-9 text-sm shadow-sm focus-visible:ring-2 focus-visible:outline-none"
                    />
                  </div>
                  <Button type="submit" size="sm" className="h-9">
                    {t("incidents.filters.apply")}
                  </Button>
                  <Button
                    type="button"
                    variant="outline"
                    size="sm"
                    className="h-9"
                    onClick={resetFilters}
                  >
                    {t("incidents.filters.clear")}
                  </Button>
                </div>
              </form>
            </div>
          </CardContent>
        </Card>

        {incidentsQuery.isPending ? (
          <LoadingState message={t("incidents.loading")} />
        ) : incidentsQuery.isError ? (
          <ErrorState
            message={t("incidents.error")}
            retryLabel={t("incidents.retry")}
            onRetry={() => {
              void incidentsQuery.refetch();
            }}
          />
        ) : !data ? null : data.items.length === 0 ? (
          <EmptyState title={t("incidents.empty")} description={t("incidents.emptyDescription")} />
        ) : (
          <div className="space-y-4">
            <ul className="space-y-3">
              {data.items.map((incident) => (
                <li key={incident.id}>
                  <Link
                    to={`/incidents/${incident.id}`}
                    className="group focus-visible:ring-ring block rounded-xl focus-visible:ring-2 focus-visible:ring-offset-2 focus-visible:outline-none"
                  >
                    <Card className="group-hover:border-primary/40 h-full transition-all group-hover:shadow-md">
                      <CardContent className="grid gap-4 p-5 lg:grid-cols-[1fr,auto] lg:items-center">
                        <div className="space-y-2">
                          <div className="flex flex-wrap items-center gap-2">
                            <span className="text-muted-foreground font-mono text-xs">
                              {incident.code}
                            </span>
                            <SeverityBadge severity={incident.severity} />
                            <IncidentStatusBadge status={incident.status} />
                          </div>
                          <h2 className="group-hover:text-primary text-base font-semibold tracking-tight">
                            {incident.title}
                          </h2>
                          <p className="text-muted-foreground line-clamp-2 text-sm">
                            {incident.summary}
                          </p>
                          <div className="text-muted-foreground flex flex-wrap items-center gap-x-4 gap-y-1 text-xs">
                            <span>
                              {t("incidents.list.started")}:{" "}
                              {formatDateTime(incident.startedAt, language)}
                            </span>
                            <span>
                              {t("incidents.list.owner")}: {incident.owner}
                            </span>
                            <span>
                              {t("incidents.list.affected", {
                                count: incident.affectedServiceIds.length,
                              })}
                            </span>
                            <span>
                              {t("incidents.list.evidence", { count: incident.evidenceCount })}
                            </span>
                          </div>
                        </div>
                        <span className="text-primary inline-flex items-center gap-1 text-sm font-semibold">
                          {t("incidents.list.view")}
                          <ArrowRight
                            className="size-4 transition-transform group-hover:translate-x-0.5"
                            aria-hidden="true"
                          />
                        </span>
                      </CardContent>
                    </Card>
                  </Link>
                </li>
              ))}
            </ul>

            {data.total > data.limit ? (
              <div className="flex flex-wrap items-center justify-between gap-3">
                <p className="text-muted-foreground text-xs">
                  {t("incidents.pagination.summary", {
                    from: data.items.length === 0 ? 0 : data.offset + 1,
                    to: Math.min(data.offset + data.items.length, data.total),
                    total: data.total,
                  })}
                </p>
                <div className="flex items-center gap-2">
                  <Button
                    variant="outline"
                    size="sm"
                    disabled={data.offset === 0}
                    onClick={() => {
                      setOffset(Math.max(0, data.offset - data.limit));
                    }}
                  >
                    {t("incidents.pagination.previous")}
                  </Button>
                  <Button
                    variant="outline"
                    size="sm"
                    disabled={data.offset + data.limit >= data.total}
                    onClick={() => {
                      setOffset(data.offset + data.limit);
                    }}
                  >
                    {t("incidents.pagination.next")}
                  </Button>
                </div>
              </div>
            ) : null}
          </div>
        )}
      </div>
    </main>
  );
}
