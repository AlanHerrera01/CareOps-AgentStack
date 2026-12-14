import { useTranslation } from "react-i18next";

import { cn } from "@/lib/utils";
import { SUPPORTED_LANGUAGES, isSupportedLanguage } from "@/lib/i18n";

export function LanguageSelector({ className }: { className?: string }) {
  const { t, i18n } = useTranslation();
  const active = isSupportedLanguage(i18n.resolvedLanguage) ? i18n.resolvedLanguage : "en";

  return (
    <div
      role="group"
      aria-label={t("language.label")}
      className={cn(
        "inline-flex items-center rounded-full border border-white/15 bg-white/5 p-0.5",
        className,
      )}
    >
      {SUPPORTED_LANGUAGES.map((language) => {
        const isActive = language === active;
        return (
          <button
            key={language}
            type="button"
            lang={language}
            aria-pressed={isActive}
            onClick={() => {
              void i18n.changeLanguage(language);
            }}
            className={cn(
              "rounded-full px-3 py-1 text-xs font-semibold tracking-wide uppercase transition-colors",
              isActive
                ? "text-nav bg-white shadow-sm"
                : "text-slate-300 hover:text-white focus-visible:text-white",
            )}
          >
            {language}
          </button>
        );
      })}
    </div>
  );
}
