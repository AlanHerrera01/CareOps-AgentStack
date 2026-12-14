import { lazy } from "react";
import { useParams, Link } from "react-router-dom";
import { useOps } from "@/hooks/useOps";
import { Panel, Status, Level, Tabs, Empty } from "@/components/shared";
import { catalog, actors, minutes, title, states } from "@/services/demo/model";
import { tr, date } from "@/lib/text";
import { Factors } from "../impact/Impact";
import { Actions, Plan, Lab, Request, Logs } from "../recovery/Workflow";
import Audit from "../audit/Audit";
const Graph = lazy(() => import("../agents/Graph"));
export default function Detail() {
  const { id } = useParams(),
    { rows, now } = useOps(),
    i = rows.find((v) => v.id === id);
  if (!i) return <Empty />;
  const tech = i.events.find((e) => e.step === 9),
    op = i.events.find((e) => e.step === 10);
  return (
    <>
      <Panel name={title(i)} extra={<Level i={i} />}>
        <div className="row">
          <code>{i.id}</code>
          <Status i={i} />
          {catalog()[i.s][0]} · {date(i.events[0].at)} · {minutes(i, now)} min
        </div>
        <Actions i={i} />
      </Panel>
      <Tabs
        list={[
          tr("Resumen"),
          tr("Investigación"),
          tr("Impacto humano"),
          tr("Agentes IA"),
          tr("Evidencias"),
          tr("Plan de recuperación"),
          "Sandbox",
          tr("Aprobaciones"),
          tr("Verificación"),
          tr("Auditoría"),
        ]}
      >
        <div className="columns">
          <Factors i={i} />
          <Panel name={tr("Cronología")}>
            {i.events.map((e, j) => (
              <div className="event" key={j}>
                {states()[e.step]}
                <small>
                  {date(e.at)} · {actors[e.role]} {e.note}
                </small>
              </div>
            ))}
          </Panel>
        </div>
        <Panel name={catalog()[i.s][2]}>
          <Logs i={i} />
        </Panel>
        <Factors i={i} />
        <Graph incident={i} />
        <Panel>
          <Logs i={i} />
        </Panel>
        <Panel>
          <Plan i={i} />
          <Link to={"/recovery-lab?id=" + i.id}>{tr("Abrir laboratorio")} →</Link>
        </Panel>
        <Lab i={i} embedded />
        <Request i={i} embedded />
        <div className="columns">
          <Panel name={tr("Verificación técnica")}>
            {tech ? (
              <>
                <p>API 200 · DB OK · Health OK · 3/3 PASS</p>
                <p>
                  {date(tech.at)} · {actors[tech.role]}
                </p>
                <Logs i={i} />
              </>
            ) : (
              tr("Pendiente")
            )}
          </Panel>
          <Panel name={tr("Verificación operativa")}>
            {op ? (
              <>
                <p>{tr("Servicio y proceso restablecidos")}</p>
                <p>
                  {op.note} · {date(op.at)} · {actors[op.role]}
                </p>
              </>
            ) : (
              tr("Pendiente")
            )}
          </Panel>
        </div>
        <Audit incident={i} />
      </Tabs>
    </>
  );
}
