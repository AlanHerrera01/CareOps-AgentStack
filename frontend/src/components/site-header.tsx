import { Activity } from "lucide-react";
import { useTranslation } from "react-i18next";
import { NavLink } from "react-router-dom";

import { LanguageSelector } from "@/components/language-selector";
import { Badge } from "@/components/ui/badge";
import { cn } from "@/lib/utils";

const NAV_ITEMS: { to: string; label: string; end?: boolean }[] = [
  { to: "/", label: "nav.home", end: true },
  { to: "/services", label: "nav.services" },
  { to: "/incidents", label: "nav.incidents" },
];

export function SiteHeader() {
  const { t } = useTranslation();

  return (
    <header className="bg-nav text-nav-foreground sticky top-0 z-40 border-b border-white/10">
      <div className="nav-surface">
        <div className="mx-auto flex w-full max-w-6xl flex-wrap items-center justify-between gap-3 px-4 py-3 sm:px-6">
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
              className="ml-1 hidden border-white/15 bg-white/5 text-slate-300 lg:inline-flex"
            >
              {t("app.phase")}
            </Badge>
          </div>
          <div className="flex items-center gap-2">
            <nav aria-label={t("nav.label")} className="flex items-center gap-1">
              {NAV_ITEMS.map((item) => (
                <NavLink
                  key={item.to}
                  to={item.to}
                  end={item.end}
                  className={({ isActive }) =>
                    cn(
                      "rounded-full px-3 py-1.5 text-xs font-semibold transition-colors",
                      isActive
                        ? "bg-white/10 text-white"
                        : "text-slate-300 hover:bg-white/5 hover:text-white",
                    )
                  }
                >
                  {t(item.label)}
                </NavLink>
              ))}
            </nav>
            <LanguageSelector />
          </div>
        </div>
      </div>
    </header>
  );
}
