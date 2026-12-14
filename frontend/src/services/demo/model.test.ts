import { expect, it } from "vitest";
import { active, advance, create, possible, seed, stage, profile } from "./model";
it("preserves deterministic priorities and injection slots", () => {
  expect(seed(1)).toEqual(seed(1));
  expect(
    seed(1)
      .filter(active)
      .map((i) => i.s),
  ).not.toContain(0);
  expect(profile(0)).toEqual([25, 3, 1, 0]);
  expect(profile(1)).toEqual([2, 0, 3, 1]);
});
it("requires validation, a technician and an unexpired request", () => {
  const request = create(1, 0, 0, 6, 0);
  expect(possible(request, 0, 1)).not.toContain(7);
  expect(possible(request, 1, 3600000)).not.toContain(7);
  expect(
    possible({ ...request, events: request.events.filter((e) => e.step !== 5) }, 1, 1),
  ).not.toContain(7);
  expect(advance(request, 1, 13, 0)).toBe(request);
  expect(stage(advance(request, 1, 13, 0, "risk"))).toBe(13);
  expect(stage(advance(request, 1, 7, 0))).toBe(7);
});
it("keeps verification separate and audit read-only", () => {
  let i = create(1, 0, 0, 1, 0);
  for (let step = 2; step <= 12; step++) {
    expect(possible(i, 3, 0)).toEqual([]);
    if (step === 10) expect(possible(i, 1, 0)).toEqual([]);
    i = advance(i, step >= 10 ? 2 : 1, step, 0);
    expect(stage(i)).toBe(step);
  }
  expect(active(i)).toBe(false);
  expect(possible(i, 1, 0)).toEqual([]);
});
it("restarts investigation on failure, escalation or rejection", () => {
  for (const step of [13, 14, 15, 16]) {
    const i = create(1, 1, 0, step === 15 ? 2 : step === 14 ? 4 : 6, 0);
    expect(possible(advance(i, 1, step, 0, "reason"), 1, 0)).toEqual([2]);
  }
});
