import { useQuery } from "@tanstack/react-query";
import { apiSource } from "@/services/api";
import { tr } from "@/lib/text";
import { Panel } from "@/components/shared";
import { Language } from "@/app/layouts/Shell";
import { HealthStatusCard } from "./health/health-status-card";
export default function Api() {
  const result = useQuery({
    queryKey: ["snapshot"],
    queryFn: ({ signal }) => apiSource.read(signal),
    retry: false,
    staleTime: 30000,
    refetchOnWindowFocus: false,
  });
  const services = result.data?.services ?? [];
  const incidents = result.data?.incidents ?? [];
  return (
    <main>
      <Language />
      <h1>{tr("API · Solo lectura · Datos sintéticos")}</h1>
      <HealthStatusCard />
      {result.isPending ? (
        <div className="skeleton" />
      ) : result.isError ? (
        <div role="alert" className="panel" style={{ marginTop: 16 }}>
          <p style={{ margin: 0, fontWeight: 600 }}>{tr("No conectado al servidor")}</p>
          <p style={{ margin: "8px 0 0", color: "var(--subtext)" }}>
            {tr("No se pudo consultar la API. Verifica la conexión con el backend o AWS.")}
          </p>
          <button className="btn" style={{ marginTop: 12 }} onClick={() => void result.refetch()}>
            {tr("Reintentar")}
          </button>
        </div>
      ) : null}
      <div className="columns">
        <Panel name={tr("Servicios")}>
          {result.isError ? (
            <p style={{ color: "var(--subtext)" }}>{tr("Sin datos (servidor no conectado).")}</p>
          ) : services.length === 0 && !result.isPending ? (
            <p style={{ color: "var(--subtext)" }}>{tr("Sin datos disponibles.")}</p>
          ) : (
            services.map((s) => (
              <p key={s.id}>
                {s.name} · {s.status}
              </p>
            ))
          )}
        </Panel>
        <Panel name={tr("Incidentes")}>
          {result.isError ? (
            <p style={{ color: "var(--subtext)" }}>{tr("Sin datos (servidor no conectado).")}</p>
          ) : incidents.length === 0 && !result.isPending ? (
            <p style={{ color: "var(--subtext)" }}>{tr("Sin datos disponibles.")}</p>
          ) : (
            incidents.map((i) => (
              <p key={i.id}>
                {i.title} · {i.status}
              </p>
            ))
          )}
        </Panel>
      </div>
    </main>
  );
}
