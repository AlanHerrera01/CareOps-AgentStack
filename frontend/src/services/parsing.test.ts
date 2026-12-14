import { describe, expect, it } from "vitest";

import { camelizeKeys } from "@/services/parsing";

describe("camelizeKeys", () => {
  it("converts snake_case keys recursively", () => {
    const raw = {
      evidence_count: 2,
      started_at: "2026-02-11T08:12:00Z",
      affected_services: [
        {
          depends_on: ["svc-ehr-core"],
          criticality: "critical",
        },
      ],
    };

    expect(camelizeKeys(raw)).toEqual({
      evidenceCount: 2,
      startedAt: "2026-02-11T08:12:00Z",
      affectedServices: [
        {
          dependsOn: ["svc-ehr-core"],
          criticality: "critical",
        },
      ],
    });
  });

  it("preserves primitive values and arrays at the root", () => {
    expect(camelizeKeys("INC-2026-0001")).toBe("INC-2026-0001");
    expect(camelizeKeys(42)).toBe(42);
    expect(camelizeKeys(null)).toBeNull();
    expect(camelizeKeys([{ observed_at: "2026-02-11T08:04:00Z" }])).toEqual([
      { observedAt: "2026-02-11T08:04:00Z" },
    ]);
  });
});
