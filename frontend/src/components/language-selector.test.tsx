import { fireEvent, render, screen } from "@testing-library/react";
import { beforeEach, describe, expect, it } from "vitest";

import i18n from "@/lib/i18n";
import { LanguageSelector } from "@/components/language-selector";

describe("LanguageSelector", () => {
  beforeEach(async () => {
    await i18n.changeLanguage("en");
    window.localStorage.clear();
  });

  it("renders both supported languages with the active one pressed", () => {
    render(<LanguageSelector />);

    expect(screen.getByRole("button", { name: "en" })).toHaveAttribute("aria-pressed", "true");
    expect(screen.getByRole("button", { name: "es" })).toHaveAttribute("aria-pressed", "false");
  });

  it("switches to Spanish and persists the choice", () => {
    render(<LanguageSelector />);

    fireEvent.click(screen.getByRole("button", { name: "es" }));

    expect(i18n.language).toBe("es");
    expect(window.localStorage.getItem("careops.language")).toBe("es");
    expect(document.documentElement.lang).toBe("es");
  });

  it("switches back to English", () => {
    render(<LanguageSelector />);

    fireEvent.click(screen.getByRole("button", { name: "es" }));
    fireEvent.click(screen.getByRole("button", { name: "en" }));

    expect(i18n.language).toBe("en");
    expect(window.localStorage.getItem("careops.language")).toBe("en");
  });
});
