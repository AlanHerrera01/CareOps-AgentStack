import { expect, it, vi, afterEach } from "vitest";
import { apiSource } from "./api";
import { demoSource } from "./demo/source";
import { seed } from "./demo/model";
afterEach(() => {
  vi.unstubAllGlobals();
  vi.unstubAllEnvs();
});
it("requests versioned collections and follows cursors", async () => {
  vi.stubEnv("VITE_API_BASE_URL", "http://localhost:8000/api/v1");
  const fetcher = vi.fn((url: string) =>
    Promise.resolve(
      Response.json({ items: [], next_cursor: url.endsWith("services") ? "p2" : null }),
    ),
  );
  vi.stubGlobal("fetch", fetcher);
  expect(await apiSource.read(new AbortController().signal)).toEqual({
    services: [],
    incidents: [],
  });
  expect(fetcher.mock.calls.map((c) => c[0])).toEqual([
    "http://localhost:8000/api/v1/catalog/services",
    "http://localhost:8000/api/v1/incidents",
    "http://localhost:8000/api/v1/catalog/services?cursor=p2",
  ]);
});
it("rejects invalid API data without using demo rows", async () => {
  vi.stubGlobal("fetch", () => Promise.resolve(Response.json({ items: [{}] })));
  const signal = new AbortController().signal;
  await expect(apiSource.read(signal)).rejects.toThrow();
  expect((await demoSource(seed(1000)).read(signal)).incidents.length).toBeGreaterThan(0);
});
