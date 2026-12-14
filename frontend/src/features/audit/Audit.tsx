import { useState } from "react";
import { useOps } from "@/hooks/useOps";
import { roles, actors, states, type Incident } from "@/services/demo/model";
import { Panel, Modal, Select, Empty } from "@/components/shared";
import { tr, date } from "@/lib/text";
import { agentNames } from "../agents/data";
export default function Audit({ incident }: { incident?: Incident }) {
  const { rows } = useOps(),
    [q, set] = useState(""),
    [kind, filter] = useState(0),
    [day, pick] = useState(""),
    [limit, more] = useState(25),
    [detail, show] = useState<string[]>([]);
  const events = (incident ? [incident] : rows)
    .flatMap((i) => i.events.map((e, j) => ({ id: i.id, e, j })))
    .sort((a, b) => b.e.at - a.e.at || b.j - a.j);
  const list = events
    .filter(
      ({ e }) =>
        (!kind || kind === e.step + 1) &&
        (!day ||
          new Date(e.at - new Date(e.at).getTimezoneOffset() * 60000)
            .toISOString()
            .startsWith(day)),
    )
    .map(({ id, e, j }) => [
      date(e.at),
      actors[e.role],
      roles()[e.role],
      states()[e.step],
      id,
      [13, 14, 15, 16].includes(e.step) ? states()[e.step] : "OK",
      "COR-" + id,
      "EV-" + id + "-" + String(j),
      (
        {
          1: agentNames[0],
          2: agentNames[1] + " / " + agentNames[2],
          3: agentNames[3],
          5: agentNames[4],
          9: agentNames[5],
        } as Record<number, string>
      )[e.step] ?? "—",
      e.note,
    ])
    .filter((l) => l.join(" ").toLowerCase().includes(q.toLowerCase()));
  return (
    <Panel name={tr("Registro de eventos")}>
      <div className="row">
        <input
          aria-label={tr("Buscar")}
          value={q}
          onChange={(e) => {
            set(e.target.value);
          }}
          placeholder={tr("Actor, agente, ID, resultado…")}
        />
        <Select
          label={tr("Acción")}
          value={kind}
          options={[tr("Todas"), ...states()]}
          onChange={filter}
        />
        <input
          type="date"
          aria-label={tr("Fecha")}
          value={day}
          onChange={(e) => {
            pick(e.target.value);
          }}
        />
      </div>
      <div className="scroll">
        <table>
          <thead>
            <tr>
              {[
                tr("Fecha"),
                tr("Actor"),
                tr("Rol"),
                tr("Acción"),
                tr("Incidente"),
                tr("Resultado"),
                tr("Correlación"),
                tr("Evidencia"),
                tr("Agente"),
              ].map((v) => (
                <th key={v}>{v}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {list.slice(0, limit).map((l) => (
              <tr key={l[7]}>
                {l.slice(0, 9).map((v, j) => (
                  <td key={j}>
                    {j === 7 ? (
                      <button
                        className="link"
                        onClick={() => {
                          show(l);
                        }}
                      >
                        {v}
                      </button>
                    ) : (
                      v
                    )}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      {!list.length && <Empty />}
      {limit < list.length && (
        <button
          className="btn"
          onClick={() => {
            more(limit + 25);
          }}
        >
          {tr("Ver más")}
        </button>
      )}
      {detail.length > 0 && (
        <Modal
          title={detail[7]}
          close={() => {
            show([]);
          }}
        >
          <pre>{detail.join("\n")}</pre>
        </Modal>
      )}
    </Panel>
  );
}
