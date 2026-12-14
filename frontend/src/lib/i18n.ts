import i18n from "i18next";
import { initReactI18next } from "react-i18next";

import en from "@/locales/en/common.json";
import es from "@/locales/es/common.json";

export const SUPPORTED_LANGUAGES = ["es", "en"] as const;

export type SupportedLanguage = (typeof SUPPORTED_LANGUAGES)[number];

const LANGUAGE_STORAGE_KEY = "careops.language";

export function isSupportedLanguage(value: unknown): value is SupportedLanguage {
  return value === "es" || value === "en";
}

function getStoredLanguage(): SupportedLanguage | null {
  try {
    const stored = window.localStorage.getItem(LANGUAGE_STORAGE_KEY);
    return isSupportedLanguage(stored) ? stored : null;
  } catch {
    return null;
  }
}

function getInitialLanguage(): SupportedLanguage {
  const stored = getStoredLanguage();
  if (stored) {
    return stored;
  }
  return navigator.language.toLowerCase().startsWith("es") ? "es" : "en";
}

void i18n.use(initReactI18next).init({
  resources: {
    en: { common: en },
    es: { common: es },
  },
  lng: getInitialLanguage(),
  fallbackLng: "en",
  supportedLngs: [...SUPPORTED_LANGUAGES],
  defaultNS: "common",
  ns: ["common"],
  interpolation: {
    escapeValue: false,
  },
  returnNull: false,
});

i18n.on("languageChanged", (language) => {
  const nextLanguage = isSupportedLanguage(language) ? language : "en";

  try {
    window.localStorage.setItem(LANGUAGE_STORAGE_KEY, nextLanguage);
  } catch {
    // Storage can be unavailable in private browsing; the UI still works.
  }

  document.documentElement.lang = nextLanguage;
});

document.documentElement.lang = isSupportedLanguage(i18n.language) ? i18n.language : "en";

export default i18n;
