import { z } from "zod";
import { getApiBaseUrl } from "./health";

const common = z.object({ id: z.uuid(), synthetic: z.literal(true), status: z.string() });
const incident = common.extend({
  title: z.string(),
  severity: z.string(),
  detected_at: z.iso.datetime({ offset: true }),
});
const service = common.extend({ name: z.string(), tier: z.string() });
export interface Snapshot {
  services: { id: string; name: string; status: string }[];
  incidents: { id: string; title: string; status: string }[];
}
export interface Source {
  read: (signal: AbortSignal) => Promise<Snapshot>;
}

async function pages<T>(path: string, schema: z.ZodType<T>, signal: AbortSignal) {
  const base = getApiBaseUrl().replace(/\/api\/v1$/, "") + "/api/v1/";
  const data: T[] = [];
  const seen = new Set<string>();
  let cursor: string | null = null;
  do {
    const response = await fetch(
      base + path + (cursor ? "?cursor=" + encodeURIComponent(cursor) : ""),
      { signal },
    );
    if (!response.ok) throw Error(String(response.status));
    const page = z
      .object({ items: z.array(schema), next_cursor: z.string().nullable().optional() })
      .parse(await response.json());
    data.push(...page.items);
    cursor = page.next_cursor ?? null;
    if (cursor && seen.has(cursor)) throw Error("Repeated cursor");
    if (cursor) seen.add(cursor);
  } while (cursor);
  return data;
}
export const apiSource: Source = {
  async read(signal) {
    const timed = AbortSignal.any([signal, AbortSignal.timeout(10000)]);
    const [services, incidents] = await Promise.all([
      pages("catalog/services", service, timed),
      pages("incidents", incident, timed),
    ]);
    return { services, incidents };
  },
};
