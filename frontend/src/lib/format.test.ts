import { describe, expect, it } from "vitest";

import { formatConfidence, formatDateTime } from "@/lib/format";

describe("formatDateTime", () => {
  it("formats an ISO timestamp in UTC for English", () => {
    const formatted = formatDateTime("2026-02-11T08:04:00Z", "en");

    expect(formatted).toContain("2026");
    expect(formatted).toContain("UTC");
    expect(formatted).toContain("08:04");
  });

  it("formats an ISO timestamp for Spanish", () => {
    const formatted = formatDateTime("2026-02-11T08:04:00Z", "es");

    expect(formatted).toContain("2026");
    expect(formatted).toContain("UTC");
  });

  it("falls back to a dash for invalid timestamps", () => {
    expect(formatDateTime("not-a-date", "en")).toBe("—");
  });
});

describe("formatConfidence", () => {
  it("renders a rounded percentage", () => {
    expect(formatConfidence(0.8)).toBe("80%");
    expect(formatConfidence(0.954)).toBe("95%");
    expect(formatConfidence(0)).toBe("0%");
  });
});
