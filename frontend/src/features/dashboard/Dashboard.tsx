import { useState, lazy } from "react";
import { Link } from "react-router-dom";
import {
  Server,
  TriangleAlert,
  Users,
  ShieldCheck,
  CalendarDays,
  SlidersHorizontal,
  ArrowRight,
  Activity,
  Bot,
  Clock3,
  CheckCircle2,
} from "lucide-react";
import { Panel, Level, Status, Select, Empty } from "@/components/shared";
import { useOps } from "@/hooks/useOps";
import {
  active,
  stage,
  profile,
  catalog,
  severity,
  title,
  minutes,
  last,
  states,
  type Incident,
} from "@/services/demo/model";
import { tr, date, number } from "@/lib/text";
import { agentNames, agentState } from "../agents/data";
import { snapshot } from "@/services/demo/source";
import { Breakdown } from "./Breakdown";
const Charts = lazy(() => import("@/components/charts/Trends"));
export default function Dashboard({ report = false }: { report?: boolean }) {
  const { rows, now } = useOps(),
    [period, setPeriod] = useState(0),
    [sev, setSev] = useState(0),
    [service, setService] = useState(0),
    [filters, toggle] = useState(false);
  const hours = [24, 12, 6][period],
    start = now - hours * 3600000;
  const data = rows.filter(
    (i) =>
      (active(i) || i.events[0].at >= start) &&
      (!sev || profile(i.s)[2] === sev - 1) &&
      (!service || i.s === service - 1),
  );
  const open = data
      .filter(active)
      .sort((a, b) => profile(a.s)[2] - profile(b.s)[2] || profile(b.s)[0] - profile(a.s)[0]),
    done = data.filter((i) => !active(i)),
    total = service ? 1 : catalog().length;
  const sum = (list: Incident[]) => list.reduce((v, i) => v + profile(i.s)[0], 0);
  const operational = total - new Set(open.map((i) => i.s)).size;
  const series = Array.from({ length: 24 }, (_, j) => {
    const end = start + (((j + 1) * hours) / 24) * 3600000,
      begin = end - (hours / 24) * 3600000;
    const list = data.filter((i) => i.events[0].at > begin && i.events[0].at <= end);
    const resolved = done.filter((i) => last(i).at > begin && last(i).at <= end);
    return {
      time: date(end, true),
      count: list.length,
      resolved: resolved.length,
      impact: sum(list),
      up:
        total -
        new Set(
          data
            .filter((i) => i.events[0].at <= end && (active(i) || last(i).at > end))
            .map((i) => i.s),
        ).size,
      requests: list.filter((i) => i.events.some((e) => e.step === 6)).length,
    };
  });
  const pending = open.filter((i) => stage(i) === 6);
  const metrics = [
    [
      Server,
      tr("Servicios monitorizados"),
      total,
      number(operational) + " " + tr("operativos"),
      "teal",
      "up",
      "services",
    ],
    [
      TriangleAlert,
      tr("Incidentes activos"),
      open.length,
      number(open.filter((i) => !profile(i.s)[2]).length) + " " + tr("de prioridad crítica"),
      "red",
      "count",
      "incidents",
    ],
    [
      Users,
      tr("Impacto humano"),
      sum(open),
      tr("Personas en riesgo de demora"),
      "purple",
      "impact",
      "impact",
    ],
    [
      ShieldCheck,
      tr("Aprobaciones pendientes"),
      pending.length,
      tr("Requieren revisión"),
      "orange",
      "requests",
      "approvals",
    ],
  ] as const;
  return (
    <>
      <div className="between pageTitle">
        <div>
          <h1>{report ? tr("Informe operativo") : tr("Panel de operaciones")}</h1>
          <div className="row sub">
            <span className="live" />
            {tr("Actualizado")} {date(now, true)} · {tr("Sede principal")}
          </div>
        </div>
        <div className="row">
          <label className="row period">
            <CalendarDays size={16} />
            <Select
              label={tr("Periodo")}
              value={period}
              onChange={setPeriod}
              options={[24, 12, 6].map((n) => tr("Últimas") + " " + number(n) + " h")}
            />
          </label>
          <button
            className="btn"
            aria-expanded={filters}
            onClick={() => {
              toggle(!filters);
            }}
          >
            <SlidersHorizontal size={16} />
            {tr("Filtros")}
            {(sev || service) > 0 ? " •" : ""}
          </button>
          {report && (
            <a
              className="btn"
              download="careops.json"
              href={
                "data:application/json;charset=utf-8," +
                encodeURIComponent(
                  JSON.stringify({
                    now,
                    data,
                    series,
                    operational,
                    filteredIncidents: snapshot(data).incidents,
                    services: snapshot(rows).services,
                  }),
                )
              }
            >
              {tr("Exportar JSON")}
            </a>
          )}
        </div>
      </div>
      {filters && (
        <div className="row">
          <Select
            label={tr("Severidad")}
            options={[tr("Todas las severidades"), ...severity()]}
            value={sev}
            onChange={setSev}
          />
          <Select
            label={tr("Servicio")}
            options={[tr("Todos los servicios"), ...catalog().map((s) => s[0])]}
            value={service}
            onChange={setService}
          />
        </div>
      )}
      <div className="metrics">
        {metrics.map(([Icon, label, value, note, tone, key, path]) => {
          const points = series.map((s) => s[key]),
            min = Math.min(...points),
            range = Math.max(...points) - min || 1;
          return (
            <Link className="panel metric" key={key} to={"/" + path}>
              <div className="row">
                <span className={"tile " + tone}>
                  <Icon size={19} />
                </span>
                {label}
              </div>
              <strong>{number(value)}</strong>
              <svg aria-hidden viewBox="0 0 100 34" className={"spark " + tone}>
                <polyline
                  fill="none"
                  stroke="currentColor"
                  strokeWidth="2"
                  strokeLinejoin="round"
                  points={points
                    .map((v, j) => [j * 4, 31 - ((v - min) * 26) / range].join(","))
                    .join(" ")}
                />
              </svg>
              <small>{note}</small>
            </Link>
          );
        })}
      </div>
      <div className="dashgrid">
        <Charts
          series={series}
          levels={severity().map((_, j) => open.filter((i) => profile(i.s)[2] === j).length)}
        />
        <Panel
          name={tr("Incidentes prioritarios")}
          extra={
            <Link className="row" to="/incidents">
              {tr("Ver todos")}
              <ArrowRight size={14} />
            </Link>
          }
        >
          <div className="scroll">
            <table>
              <thead>
                <tr>
                  {[tr("Incidente"), tr("Severidad"), tr("Impacto"), tr("Estado")].map((v) => (
                    <th key={v}>{v}</th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {open.slice(0, 6).map((i) => (
                  <tr key={i.id}>
                    <td>
                      <Link to={"/incidents/" + i.id}>
                        {title(i)}
                        <small>
                          <code>{i.id}</code> · {minutes(i, now)} min
                        </small>
                      </Link>
                    </td>
                    <td>
                      <Level i={i} />
                    </td>
                    <td>
                      <span className="row">
                        <Users size={15} />
                        {profile(i.s)[0]}
                      </span>
                    </td>
                    <td>
                      <Status i={i} />
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          {!open.length && <Empty />}
        </Panel>
        <Panel
          name={tr("Agentes IA")}
          extra={
            <Link className="row" to="/agents">
              {tr("Ver agentes")}
              <ArrowRight size={14} />
            </Link>
          }
        >
          {agentNames.map((name, j) => {
            const state = agentState(open, j);
            return (
              <div className="between item" key={name}>
                <span className="row">
                  <Bot size={17} color="#818cf8" />
                  {name}
                </span>
                <span className={"badge " + state.tone}>
                  <span className="dot" />
                  {state.name}
                </span>
              </div>
            );
          })}
        </Panel>
        <Panel name={tr("Actividad reciente")}>
          {[...data]
            .sort((a, b) => last(b).at - last(a).at)
            .slice(0, 5)
            .map((i) => (
              <Link className="between item" key={i.id} to={"/incidents/" + i.id}>
                <code>{i.id}</code>
                {states()[stage(i)]}
                <small>{date(last(i).at)}</small>
              </Link>
            ))}
        </Panel>
        <Panel name={tr("Recuperaciones")}>
          <p className="row">
            <CheckCircle2 />
            {done.length} {tr("exitosas")}
          </p>
          <p className="row">
            <Clock3 />
            MTTR{" "}
            {done.length
              ? number(done.reduce((a, i) => a + minutes(i, now), 0) / done.length) + " min"
              : "—"}
          </p>
          <p className="row">
            <Activity />
            {tr("Disponibilidad actual")} {number((100 * operational) / total)}%
          </p>
          {pending.map((i) => (
            <Link key={i.id} to="/approvals">
              {tr("Revisar")} {i.id}
            </Link>
          ))}
        </Panel>
      </div>
      <Breakdown data={data} now={now} />
    </>
  );
}
