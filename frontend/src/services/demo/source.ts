import { active, catalog, states, stage, title, type Incident } from "./model";
import type { Source, Snapshot } from "../api";
export function snapshot(rows: Incident[]): Snapshot {
  return {
    services: catalog().map(([name], j) => ({
      name,
      id: String(j),
      status: rows.some((i) => i.s === j && active(i)) ? "down" : "up",
    })),
    incidents: rows.map((i) => ({ id: i.id, title: title(i), status: states()[stage(i)] })),
  };
}
export function demoSource(rows: Incident[]): Source {
  return { read: () => Promise.resolve(snapshot(rows)) };
}
