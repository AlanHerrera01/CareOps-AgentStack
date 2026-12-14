import { useState } from "react";
import { Link } from "react-router-dom";
import { Panel, Badge, Modal } from "@/components/shared";
import { useOps } from "@/hooks/useOps";
import { active, catalog, dependencies, profile, severity } from "@/services/demo/model";
import { tr, date } from "@/lib/text";
export default function Services() {
  const { rows, now } = useOps(),
    [grid, set] = useState(true),
    [s, show] = useState(-1),
    items = catalog();
  function info(j: number) {
    const down = rows.some((i) => i.s === j && active(i));
    return (
      <>
        <Badge tone={down ? "red" : "green"}>
          {down ? tr("Interrumpido") : tr("Operativo")} · {down ? 0 : 100}%
        </Badge>
        <small>
          {j < 2 ? tr("Simulador") : tr("Conceptual")} · {severity()[profile(j)[2]]} · Bogotá ·{" "}
          {date(now, true)}
        </small>
      </>
    );
  }
  return (
    <>
      <button
        className="btn"
        onClick={() => {
          set(!grid);
        }}
      >
        {grid ? tr("Ver tabla") : tr("Ver tarjetas")}
      </button>
      {grid ? (
        <div className="columns">
          {items.map(([name], j) => (
            <Panel
              key={name}
              name={
                <button
                  className="link"
                  onClick={() => {
                    show(j);
                  }}
                >
                  {name}
                </button>
              }
            >
              {info(j)}
            </Panel>
          ))}
        </div>
      ) : (
        <Panel>
          <div className="scroll">
            <table>
              <tbody>
                {items.map(([name], j) => (
                  <tr key={name}>
                    <td>
                      <button
                        className="link"
                        onClick={() => {
                          show(j);
                        }}
                      >
                        {name}
                      </button>
                    </td>
                    <td>{info(j)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </Panel>
      )}
      {s >= 0 && (
        <Modal
          title={items[s][0]}
          close={() => {
            show(-1);
          }}
          drawer
        >
          {info(s)}
          <h2>{tr("Dependencias")}</h2>
          {dependencies[s].map((v) => (
            <button
              key={v}
              onClick={() => {
                show(v);
              }}
            >
              {items[v][0]}
            </button>
          ))}
          <h2>{tr("Incidentes")}</h2>
          {rows
            .filter((i) => i.s === s)
            .map((i) => (
              <Link key={i.id} to={"/incidents/" + i.id}>
                {i.id}
              </Link>
            ))}
        </Modal>
      )}
    </>
  );
}
