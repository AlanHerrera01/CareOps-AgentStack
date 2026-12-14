import { useMutation } from "@tanstack/react-query";
import { z } from "zod";
import { getApiBaseUrl } from "@/services/health";
import { tr } from "@/lib/text";
import { Badge } from "@/components/shared";

const service = z.object({ id: z.uuid(), name: z.string() });
const detail = z.object({
  service,
  dependencies: z.array(z.object({ target_service_id: z.uuid(), kind: z.string() })),
});

async function traceScheduling() {
  const signal = AbortSignal.timeout(10000);
  const start = performance.now();
  let requests = 0;
  async function read(path: string): Promise<unknown> {
    const response = await fetch(getApiBaseUrl() + "/api/v1/catalog/" + path, {
      signal,
      cache: "no-store",
    });
    if (!response.ok) throw Error(String(response.status));
    requests++;
    return response.json();
  }
  const { items } = z
    .object({ items: z.array(z.object({ name: z.string(), service_ids: z.array(z.uuid()) })) })
    .parse(await read("workflows"));
  const flow = items.find((item) => item.name === "Registration and scheduling");
  if (!flow) throw Error("Workflow unavailable");
  const nodes = await Promise.all(
    flow.service_ids.map(async (id) => detail.parse(await read("services/" + id))),
  );
  const targets = nodes.flatMap((node) =>
    node.dependencies
      .filter((edge) => edge.kind === "data")
      .map((edge) => ({ source: node.service.name, id: edge.target_service_id })),
  );
  const paths = await Promise.all(
    targets.map(async (edge) => ({
      source: edge.source,
      target: detail.parse(await read("services/" + edge.id)).service.name,
    })),
  );
  return { flow: flow.name, paths, requests, elapsed: Math.round(performance.now() - start) };
}
export function DependencyTrace() {
  const trace = useMutation({ mutationFn: traceScheduling, retry: false });
  return (
    <section className="stack">
      <h2>{tr("Dependencias de citas")}</h2>
      <small>{tr("Catálogo de la API · Datos sintéticos")}</small>
      <button
        className="btn primary"
        disabled={trace.isPending}
        onClick={() => {
          trace.mutate();
        }}
      >
        {trace.isPending ? tr("Consultando catálogo…") : tr("Consultar dependencias")}
      </button>
      {trace.isError && (
        <p role="alert">{tr("No se pudo verificar el catálogo. Inténtalo de nuevo.")}</p>
      )}
      {trace.data && (
        <div className="stack" role="status">
          <div className="row">
            <Badge tone="green">{tr("Consulta completada")}</Badge>
            <code>
              {trace.data.requests} GET · {trace.data.elapsed} ms
            </code>
          </div>
          <strong>{trace.data.flow}</strong>
          {trace.data.paths.map(({ source, target }) => (
            <div className="item stack" key={source + target}>
              <span>↳ {source}</span>
              <strong>&emsp;↳ {target}</strong>
            </div>
          ))}
          {!trace.data.paths.length && <p>{tr("Sin dependencias de datos en el catálogo")}</p>}
          <small>{tr("Esta consulta identifica dependencias, no mide disponibilidad.")}</small>
        </div>
      )}
    </section>
  );
}
