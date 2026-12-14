import i18n from "./i18n";
import messages from "@/locales/en/operations.json";
i18n.addResourceBundle("en", "operations", messages);
i18n.addResourceBundle(
  "es",
  "operations",
  Object.fromEntries(Object.keys(messages).map((k) => [k, k])),
);
export const tr = (key: string) =>
  i18n.t(key, { ns: "operations", keySeparator: false, nsSeparator: false, defaultValue: key });
export const number = (v: number) =>
  new Intl.NumberFormat(i18n.language, { maximumFractionDigits: 1 }).format(v);
export const date = (v: number, short = false) =>
  new Intl.DateTimeFormat(i18n.language, {
    dateStyle: short ? undefined : "short",
    timeStyle: "short",
  }).format(v);
export const switchLanguage = () => void i18n.changeLanguage(i18n.language === "es" ? "en" : "es");
