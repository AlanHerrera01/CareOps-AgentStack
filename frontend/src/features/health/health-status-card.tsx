import { CircleCheck, LoaderCircle, RefreshCw, ServerOff } from "lucide-react";
import { useTranslation } from "react-i18next";

import { Button } from "@/components/ui/button";
import {
  Card,
  CardContent,
  CardDescription,
  CardFooter,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { useHealthCheck, type HealthCheckState } from "@/hooks/use-health-check";
import { cn } from "@/lib/utils";
import { getHealthEndpoint } from "@/services/health";

const statusStyles: Record<HealthCheckState["status"], string> = {
  loading: "bg-muted text-muted-foreground",
  online: "bg-emerald-500/10 text-emerald-700 dark:text-emerald-400",
  offline: "bg-destructive/10 text-destructive",
};

const statusTranslationKeys: Record<HealthCheckState["status"], string> = {
  loading: "health.checking",
  online: "health.online",
  offline: "health.offline",
};

function StatusIcon({ status }: { status: HealthCheckState["status"] }) {
  if (status === "loading") {
    return <LoaderCircle className="size-4 animate-spin" aria-hidden="true" />;
  }

  if (status === "online") {
    return (
      <CircleCheck className="size-4 text-emerald-600 dark:text-emerald-400" aria-hidden="true" />
    );
  }

  return <ServerOff className="size-4 text-destructive" aria-hidden="true" />;
}

export function HealthStatusCard() {
  const { state, retry } = useHealthCheck();
  const { t } = useTranslation();

  const health = state.status === "online" ? state.health : null;
  const statusLabel = t(statusTranslationKeys[state.status]);
  const errorMessage = state.status === "offline" ? t(`health.errors.${state.reason}`) : null;

  return (
    <Card className="w-full min-w-0 max-w-2xl bg-card ring-border" aria-label={t("health.title")}>
      <CardHeader>
        <div className="flex flex-wrap items-start justify-between gap-4">
          <div className="space-y-1">
            <CardTitle className="flex items-center gap-2" aria-live="polite">
              <StatusIcon status={state.status} />
              {t("health.title")}
            </CardTitle>
            <CardDescription>{t("health.description")}</CardDescription>
          </div>
          <span
            aria-live="polite"
            className={cn(
              "inline-flex shrink-0 items-center gap-1.5 rounded-full px-2.5 py-1 text-xs font-medium",
              statusStyles[state.status],
            )}
          >
            <span className="size-1.5 rounded-full bg-current" aria-hidden="true" />
            {statusLabel}
          </span>
        </div>
      </CardHeader>

      <CardContent className="space-y-4">
        <dl className="grid gap-3 text-sm sm:grid-cols-3">
          <div className="space-y-0.5">
            <dt className="text-xs text-muted-foreground">{t("health.service")}</dt>
            <dd className="font-medium">{health?.service ?? "—"}</dd>
          </div>
          <div className="space-y-0.5">
            <dt className="text-xs text-muted-foreground">{t("health.version")}</dt>
            <dd className="font-medium">{health?.version ?? "—"}</dd>
          </div>
          <div className="space-y-0.5">
            <dt className="text-xs text-muted-foreground">{t("health.environment")}</dt>
            <dd className="font-medium">{health?.environment ?? "—"}</dd>
          </div>
        </dl>

        <div className="space-y-1.5">
          <p className="text-xs text-muted-foreground">{t("health.endpoint")}</p>
          <code className="block overflow-x-auto rounded-lg bg-muted px-3 py-2 font-mono text-xs break-all text-muted-foreground">
            GET {getHealthEndpoint()}
          </code>
        </div>

        {errorMessage ? (
          <p
            role="alert"
            className="rounded-lg border border-destructive/20 bg-destructive/5 px-3 py-2 text-sm text-destructive"
          >
            {errorMessage}
          </p>
        ) : null}

        {state.status === "offline" ? (
          <p className="text-sm text-muted-foreground">
            {t("health.emptyHint")}
          </p>
        ) : null}
      </CardContent>

      <CardFooter className="justify-between gap-3">
        <span className="text-xs text-muted-foreground">{t("health.phase")}</span>
        <Button
          type="button"
          size="sm"
          variant="outline"
          onClick={retry}
          disabled={state.status === "loading"}
        >
          <RefreshCw className={cn("size-3.5", state.status === "loading" && "animate-spin")} />
          {t("health.retry")}
        </Button>
      </CardFooter>
    </Card>
  );
}

