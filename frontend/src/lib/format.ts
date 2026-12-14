const DATE_LOCALES = {
  en: "en-US",
  es: "es-ES",
} as const;

const DATE_TIME_FORMAT: Intl.DateTimeFormatOptions = {
  year: "numeric",
  month: "short",
  day: "2-digit",
  hour: "2-digit",
  minute: "2-digit",
  timeZone: "UTC",
  timeZoneName: "short",
};

export function formatDateTime(value: string, language: string): string {
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) {
    return "—";
  }

  const locale = language === "es" ? DATE_LOCALES.es : DATE_LOCALES.en;
  return new Intl.DateTimeFormat(locale, DATE_TIME_FORMAT).format(date);
}

export function formatConfidence(value: number): string {
  return `${String(Math.round(value * 100))}%`;
}
