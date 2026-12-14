import { useTranslation } from "react-i18next";

import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { HttpError } from "@/services/http";
import type { HealthResponse } from "@/types/health";

export type HealthCardState =
  | { status: "loading" }
  | { status: "success"; health: HealthResponse }
  | { status: "error"; error: unknown; endpoint: string };

interface HealthCardProps {
  state: HealthCardState;
  endpoint: string;
  onRetry: () => void;
}

export function HealthCard({ state, endpoint, onRetry }: HealthCardProps) {
  const { t } = useTranslation();

  return (
    <Card className="w-full overflow-hidden">
      <CardHeader className="border-border bg-muted/40 flex-row items-center justify-between gap-3 border-b py-4">
        <div>
          <CardTitle className="text-base">{t("health.title")}</CardTitle>
          <p className="text-muted-foreground text-xs">{t("health.subtitle")}</p>
        </div>
        <StatusPill state={state} />
      </CardHeader>
      <CardContent className="space-y-3 pt-4 text-sm">
        <dl className="grid grid-cols-[auto,1fr] gap-x-4 gap-y-1.5">
          <dt className="text-muted-foreground">{t("health.service")}</dt>
          <dd className="font-medium">{state.status === "success" ? state.health.service : "—"}</dd>
          <dt className="text-muted-foreground">{t("health.version")}</dt>
          <dd className="font-medium">{state.status === "success" ? state.health.version : "—"}</dd>
          <dt className="text-muted-foreground">{t("health.endpoint")}</dt>
          <dd className="text-muted-foreground truncate font-mono text-xs">{endpoint}</dd>
        </dl>

        {state.status === "error" ? (
          <div className="border-critical/20 bg-critical/5 flex flex-col gap-2 rounded-lg border p-3">
            <p className="text-critical text-xs">{errorMessage(state.error, t)}</p>
            <button
              type="button"
              onClick={onRetry}
              className="border-critical/30 bg-card text-critical hover:bg-critical/10 self-start rounded-md border px-3 py-1 text-xs font-semibold transition-colors"
            >
              {t("health.retry")}
            </button>
          </div>
        ) : null}
      </CardContent>
    </Card>
  );
}

function StatusPill({ state }: { state: HealthCardState }) {
  const { t } = useTranslation();

  if (state.status === "loading") {
    return (
      <Badge variant="outline" className="gap-1.5">
        <span className="bg-warning size-2 animate-pulse rounded-full" aria-hidden="true" />
        {t("health.checking")}
      </Badge>
    );
  }

  if (state.status === "success") {
    return (
      <Badge variant="success" className="gap-1.5">
        <span className="bg-success size-2 rounded-full" aria-hidden="true" />
        {t("health.online")}
      </Badge>
    );
  }

  return (
    <Badge variant="critical" className="gap-1.5">
      <span className="bg-critical size-2 rounded-full" aria-hidden="true" />
      {t("health.offline")}
    </Badge>
  );
}

function errorMessage(error: unknown, t: (key: string) => string): string {
  if (error instanceof HttpError) {
    return t(`health.errors.${error.reason}`);
  }
  return t("health.errors.network");
}
