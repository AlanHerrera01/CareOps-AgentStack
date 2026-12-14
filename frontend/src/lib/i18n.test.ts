import { describe, expect, it } from "vitest";

import { SUPPORTED_LANGUAGES, isSupportedLanguage } from "@/lib/i18n";

describe("i18n helpers", () => {
  it("supports exactly Spanish and English", () => {
    expect(SUPPORTED_LANGUAGES).toEqual(["es", "en"]);
  });

  it("narrows supported language codes", () => {
    expect(isSupportedLanguage("es")).toBe(true);
    expect(isSupportedLanguage("en")).toBe(true);
    expect(isSupportedLanguage("fr")).toBe(false);
    expect(isSupportedLanguage(undefined)).toBe(false);
  });
});
