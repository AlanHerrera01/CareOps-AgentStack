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
  });
  return (
    <main>
      <Language />
      <h1>{tr("API · Solo lectura · Datos sintéticos")}</h1>
      <HealthStatusCard />
      {result.isPending ? (
        <div className="skeleton" />
      ) : result.isError ? (
        <p role="alert">
          {tr("No se pudo consultar la API")}{" "}
          <button className="btn" onClick={() => void result.refetch()}>
            {tr("Reintentar")}
          </button>
        </p>
      ) : (
        <div className="columns">
          <Panel name={tr("Servicios")}>
            {result.data.services.map((s) => (
              <p key={s.id}>
                {s.name} · {s.status}
              </p>
            ))}
          </Panel>
          <Panel name={tr("Incidentes")}>
            {result.data.incidents.map((i) => (
              <p key={i.id}>
                {i.title} · {i.status}
              </p>
            ))}
          </Panel>
        </div>
      )}
    </main>
  );
}
