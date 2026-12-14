import { useTranslation } from "react-i18next";

import { Button } from "@/components/ui/button";
import { isSupportedLanguage, SUPPORTED_LANGUAGES, type SupportedLanguage } from "@/lib/i18n";

export function LanguageSwitcher() {
  const { i18n, t } = useTranslation();
  const currentLanguage: SupportedLanguage = isSupportedLanguage(i18n.resolvedLanguage)
    ? i18n.resolvedLanguage
    : isSupportedLanguage(i18n.language)
      ? i18n.language
      : "en";

  const changeLanguage = (language: SupportedLanguage) => {
    void i18n.changeLanguage(language);
  };

  return (
    <div
      role="group"
      aria-label={t("language.label")}
      className="flex items-center gap-1 rounded-lg border bg-background/80 p-1 shadow-xs backdrop-blur"
    >
      {SUPPORTED_LANGUAGES.map((language) => (
        <Button
          key={language}
          type="button"
          size="sm"
          variant={currentLanguage === language ? "secondary" : "ghost"}
          aria-pressed={currentLanguage === language}
          aria-label={t(`language.${language}`)}
          onClick={() => {
            changeLanguage(language);
          }}
        >
          {language.toUpperCase()}
        </Button>
      ))}
    </div>
  );
}
