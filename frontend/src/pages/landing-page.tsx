import { ArrowRight, Layers, LifeBuoy, ShieldCheck, Workflow } from "lucide-react";
import { useTranslation } from "react-i18next";

import { HealthCard, type HealthCardState } from "@/components/health-card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { useHealth } from "@/hooks/use-health";
import { getHealthEndpoint } from "@/services/health";

const LAYERS = ["presentation", "application", "domain", "infrastructure"] as const;

const CAPABILITY_ICONS = {
  agents: Workflow,
  sandbox: LifeBuoy,
  approval: ShieldCheck,
} as const;

export function LandingPage() {
  const { t } = useTranslation();
  const healthQuery = useHealth();

  const state: HealthCardState = healthQuery.isPending
    ? { status: "loading" }
    : healthQuery.isError
      ? { status: "error", error: healthQuery.error, endpoint: getHealthEndpoint() }
      : { status: "success", health: healthQuery.data };

  return (
    <main id="main-content" className="flex-1">
      <section className="hero-surface border-border border-b">
        <div className="mx-auto grid w-full max-w-6xl gap-10 px-4 py-14 sm:px-6 lg:grid-cols-[1.15fr,0.85fr] lg:items-center lg:py-20">
          <div className="space-y-6">
            <div className="flex flex-wrap items-center gap-2">
              <Badge variant="default">{t("app.eyebrow")}</Badge>
              <Badge variant="outline">{t("app.synthetic")}</Badge>
              <Badge variant="outline">{t("app.noDiagnosis")}</Badge>
            </div>
            <h1 className="text-foreground max-w-2xl text-4xl font-semibold tracking-tight text-balance sm:text-5xl">
              {t("app.headline")}
            </h1>
            <p className="text-muted-foreground max-w-2xl text-base leading-relaxed text-pretty sm:text-lg">
              {t("app.subtitle")}
            </p>
            <div className="flex flex-wrap items-center gap-3">
              <Button asChild size="lg">
                <a href="#system-status">
                  {t("app.statusCta")}
                  <ArrowRight className="size-4" aria-hidden="true" />
                </a>
              </Button>
              <Button asChild size="lg" variant="outline">
                <a href="#architecture">
                  <Layers className="size-4" aria-hidden="true" />
                  {t("app.architectureCta")}
                </a>
              </Button>
            </div>
          </div>
          <div id="system-status" className="scroll-mt-24">
            <HealthCard
              state={state}
              endpoint={getHealthEndpoint()}
              onRetry={() => {
                void healthQuery.refetch();
              }}
            />
          </div>
        </div>
      </section>

      <section id="architecture" className="border-border bg-card scroll-mt-24 border-b">
        <div className="mx-auto w-full max-w-6xl px-4 py-14 sm:px-6">
          <div className="max-w-2xl space-y-2">
            <h2 className="text-2xl font-semibold tracking-tight sm:text-3xl">
              {t("app.architectureTitle")}
            </h2>
            <p className="text-muted-foreground">{t("app.architectureSubtitle")}</p>
          </div>
          <div className="mt-8 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
            {LAYERS.map((layer, index) => (
              <Card key={layer} className="h-full">
                <CardHeader className="gap-2 pb-3">
                  <span className="bg-primary/10 text-primary flex size-8 items-center justify-center rounded-lg text-xs font-semibold">
                    {String(index + 1).padStart(2, "0")}
                  </span>
                  <CardTitle className="text-base">{t(`app.layers.${layer}`)}</CardTitle>
                </CardHeader>
                <CardContent className="text-muted-foreground pt-0 text-sm">
                  {t(`app.layerDescriptions.${layer}`)}
                </CardContent>
              </Card>
            ))}
          </div>
        </div>
      </section>

      <section className="bg-background">
        <div className="mx-auto w-full max-w-6xl px-4 py-14 sm:px-6">
          <div className="max-w-2xl space-y-2">
            <h2 className="text-2xl font-semibold tracking-tight sm:text-3xl">
              {t("app.capabilitiesTitle")}
            </h2>
            <p className="text-muted-foreground">{t("app.capabilitiesSubtitle")}</p>
          </div>
          <div className="mt-8 grid gap-4 lg:grid-cols-3">
            {(Object.keys(CAPABILITY_ICONS) as (keyof typeof CAPABILITY_ICONS)[]).map((key) => {
              const Icon = CAPABILITY_ICONS[key];
              return (
                <Card key={key} className="h-full">
                  <CardHeader className="gap-3">
                    <span className="bg-agent/10 text-agent flex size-10 items-center justify-center rounded-lg">
                      <Icon className="size-5" aria-hidden="true" />
                    </span>
                    <div className="space-y-1">
                      <Badge variant="outline" className="text-[10px] tracking-wide uppercase">
                        {t("app.planned")}
                      </Badge>
                      <CardTitle className="text-base">{t(`app.cards.${key}.title`)}</CardTitle>
                    </div>
                  </CardHeader>
                  <CardContent className="pt-0">
                    <CardDescription>{t(`app.cards.${key}.description`)}</CardDescription>
                  </CardContent>
                </Card>
              );
            })}
          </div>
        </div>
      </section>
    </main>
  );
}
