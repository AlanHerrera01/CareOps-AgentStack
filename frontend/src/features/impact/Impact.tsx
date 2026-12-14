import { Link } from "react-router-dom";
import { useOps } from "@/hooks/useOps";
import { Panel, Level } from "@/components/shared";
import { active, profile, title, minutes, catalog, type Incident } from "@/services/demo/model";
import { tr } from "@/lib/text";
export function Factors({ i }: { i: Incident }) {
  const [people, rooms, , alt] = profile(i.s);
  return (
    <Panel name={tr("Impacto potencial")} extra={<Level i={i} />}>
      <div className="row">
        <strong>{people}</strong>
        {tr("personas")} · {rooms} {tr("consultorios")}
      </div>
      <p>
        {catalog()[i.s][0]} · {catalog()[i.s][4]} ·{" "}
        {alt ? tr("Con alternativa") : tr("Sin alternativa")}
      </p>
      <p>
        {alt
          ? tr("La contingencia reduce la urgencia.")
          : tr("La falta de alternativa y el volumen de personas elevan la prioridad.")}
      </p>
      <small>
        {tr(
          "Estimación sintética por proceso y capacidad. La demanda real puede variar. Sin uso clínico.",
        )}
      </small>
    </Panel>
  );
}
export default function Impact({ continuity = false }: { continuity?: boolean }) {
  const { rows, now } = useOps(),
    list = rows.filter(active).sort((a, b) => profile(b.s)[0] - profile(a.s)[0]);
  const sum = (n: number) => list.reduce((v, i) => v + profile(i.s)[n], 0);
  return (
    <>
      <Panel name={continuity ? tr("Procedimientos aprobados") : tr("Matriz de criticidad")}>
        <p>
          {sum(0)} {tr("personas")} · {sum(1)} {tr("consultorios")} · {list.length} {tr("procesos")}{" "}
          · {list.length - sum(3)} {tr("sin alternativa")} ·{" "}
          {list.reduce((a, i) => a + Math.max(2, profile(i.s)[1]), 0)} {tr("empleados estimados")}
        </p>
        {list.map((i) => (
          <div className="between item" key={i.id}>
            <Link to={"/incidents/" + i.id}>{title(i)}</Link>
            <Level i={i} />
            <span>{catalog()[i.s][4]}</span>
            <b>
              {profile(i.s)[0]} · {minutes(i, now)} min
            </b>
            {continuity && (
              <p>
                {catalog()[i.s][5]} · Laura Gómez ·{" "}
                {profile(i.s)[3] ? tr("Disponible") : tr("Requiere escalamiento")}
              </p>
            )}
          </div>
        ))}
      </Panel>
      {!continuity && (
        <div className="columns">
          {list.map((i) => (
            <Factors key={i.id} i={i} />
          ))}
        </div>
      )}
    </>
  );
}
