import { Activity } from "lucide-react";
import { useTranslation } from "react-i18next";

import { LanguageSelector } from "@/components/language-selector";
import { Badge } from "@/components/ui/badge";

export function SiteHeader() {
  const { t } = useTranslation();

  return (
    <header className="bg-nav text-nav-foreground sticky top-0 z-40 border-b border-white/10">
      <div className="nav-surface">
        <div className="mx-auto flex w-full max-w-6xl items-center justify-between gap-4 px-4 py-3 sm:px-6">
          <div className="flex items-center gap-3">
            <span className="bg-primary text-primary-foreground flex size-9 items-center justify-center rounded-lg shadow-sm">
              <Activity className="size-5" aria-hidden="true" />
            </span>
            <div className="leading-tight">
              <p className="text-sm font-semibold text-white">{t("app.name")}</p>
              <p className="text-xs text-slate-400">{t("app.edition")}</p>
            </div>
            <Badge
              variant="outline"
              className="ml-1 hidden border-white/15 bg-white/5 text-slate-300 sm:inline-flex"
            >
              {t("app.phase")}
            </Badge>
          </div>
          <LanguageSelector />
        </div>
      </div>
    </header>
  );
}
