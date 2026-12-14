import { GitBranch, Server } from "lucide-react";
import { useTranslation } from "react-i18next";

import { EmptyState, ErrorState, LoadingState } from "@/components/feedback";
import { CriticalityBadge } from "@/components/incident-badges";
import { PageHeader } from "@/components/page-header";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { useServices } from "@/hooks/use-services";
import type { Service } from "@/types/catalog";

export function ServicesPage() {
  const { t } = useTranslation();
  const servicesQuery = useServices();

  return (
    <main id="main-content" className="flex-1">
      <PageHeader
        eyebrow={t("nav.services")}
        title={t("services.title")}
        description={t("services.subtitle")}
      >
        {servicesQuery.data ? (
          <Badge variant="outline">
            {t("services.total", { count: servicesQuery.data.total })}
          </Badge>
        ) : null}
      </PageHeader>

      <div className="mx-auto w-full max-w-6xl px-4 py-10 sm:px-6">
        {servicesQuery.isPending ? (
          <LoadingState message={t("services.loading")} />
        ) : servicesQuery.isError ? (
          <ErrorState
            message={t("services.error")}
            retryLabel={t("services.retry")}
            onRetry={() => {
              void servicesQuery.refetch();
            }}
          />
        ) : servicesQuery.data.items.length === 0 ? (
          <EmptyState title={t("services.empty")} description={t("services.emptyDescription")} />
        ) : (
          <ul className="grid gap-4 md:grid-cols-2 xl:grid-cols-3">
            {servicesQuery.data.items.map((service) => (
              <li key={service.id}>
                <ServiceCard service={service} />
              </li>
            ))}
          </ul>
        )}
      </div>
    </main>
  );
}

function ServiceCard({ service }: { service: Service }) {
  const { t } = useTranslation();

  return (
    <Card className="flex h-full flex-col">
      <CardHeader className="gap-2 pb-3">
        <div className="flex items-start justify-between gap-3">
          <span className="bg-primary/10 text-primary flex size-9 items-center justify-center rounded-lg">
            <Server className="size-4.5" aria-hidden="true" />
          </span>
          <CriticalityBadge criticality={service.criticality} />
        </div>
        <CardTitle className="text-base">{service.name}</CardTitle>
        <p className="text-muted-foreground font-mono text-xs">{service.id}</p>
      </CardHeader>
      <CardContent className="flex flex-1 flex-col gap-4 pt-0">
        <p className="text-muted-foreground text-sm leading-relaxed">{service.description}</p>
        <div className="mt-auto space-y-3">
          <div className="flex flex-wrap items-center gap-2">
            <Badge variant="outline">{t(`services.tiers.${String(service.tier)}`)}</Badge>
            <Badge variant="outline">{t("services.tier", { tier: service.tier })}</Badge>
          </div>
          <div className="space-y-1.5">
            <p className="text-muted-foreground flex items-center gap-1.5 text-xs font-semibold tracking-wide uppercase">
              <GitBranch className="size-3.5" aria-hidden="true" />
              {t("services.dependsOn")}
            </p>
            {service.dependsOn.length === 0 ? (
              <p className="text-muted-foreground text-xs">{t("services.noDependencies")}</p>
            ) : (
              <ul className="flex flex-wrap gap-1.5">
                {service.dependsOn.map((dependency) => (
                  <li key={dependency}>
                    <Badge variant="outline" className="font-mono text-[10px]">
                      {dependency}
                    </Badge>
                  </li>
                ))}
              </ul>
            )}
          </div>
        </div>
      </CardContent>
    </Card>
  );
}
