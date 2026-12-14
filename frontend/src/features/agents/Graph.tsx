import { useState, useSyncExternalStore } from "react";
import { ReactFlow, Controls, Background, MiniMap, Position, MarkerType } from "@xyflow/react";
import "@xyflow/react/dist/style.css";
import { Bot, Server, Database, Workflow, Hospital } from "lucide-react";
import { useOps } from "@/hooks/useOps";
import {
  active,
  catalog,
  center,
  dependencies,
  profile,
  title,
  type Incident,
} from "@/services/demo/model";
import { tr, date } from "@/lib/text";
import { Panel, Modal, Select, Badge } from "@/components/shared";
import { agentNames, agentTasks, agentState } from "./data";
import { DependencyTrace } from "./DependencyTrace";
const narrow = window.matchMedia("(max-width: 720px)");
function subscribe(handle: () => void) {
  narrow.addEventListener("change", handle);
  return () => {
    narrow.removeEventListener("change", handle);
  };
}
export default function Graph({
  services = false,
  incident,
}: {
  services?: boolean;
  incident?: Incident;
}) {
  const mobile = useSyncExternalStore(subscribe, () => narrow.matches);
  const { rows, dark } = useOps(),
    list = rows.filter(active),
    [index, set] = useState(0),
    [chosen, choose] = useState(-1);
  const i = incident ?? list.at(index),
    s = services ? index : (i?.s ?? 0),
    items = catalog();
  const chain = [s];
  for (const n of chain)
    for (const child of dependencies[n]) if (!chain.includes(child)) chain.push(child);
  const names = services
    ? [
        center(),
        ...chain.map((n) => items[n][0]),
        items[s][4],
        ...(profile(s)[1] ? [tr("Consultorios")] : []),
      ]
    : agentNames;
  const pairs = services
    ? [
        [0, 1],
        ...chain.flatMap((v, j) => dependencies[v].map((d) => [j + 1, chain.indexOf(d) + 1])),
        [1, chain.length + 1],
        ...(profile(s)[1] ? [[chain.length + 1, chain.length + 2]] : []),
      ]
    : [
        [0, 1],
        [0, 2],
        [1, 3],
        [2, 3],
        [3, 4],
        [4, 5],
      ];
  const affected = new Set(chain.flatMap((v, j) => (list.some((x) => x.s === v) ? [j + 1] : [])));
  for (let j = chain.length; j > 1; j--)
    if (affected.has(j)) pairs.filter((p) => p[1] === j).forEach((p) => affected.add(p[0]));
  if (affected.has(1)) {
    affected.add(chain.length + 1);
    affected.add(chain.length + 2);
  }
  const nodes = names.map((name, j) => {
    const status = agentState(i ? [i] : [], j),
      Icon = !services
        ? Bot
        : !j
          ? Hospital
          : chain[j - 1] === 5
            ? Database
            : j > chain.length
              ? Workflow
              : Server;
    const pos = services
      ? j > chain.length
        ? [j - chain.length, 1]
        : [j, 0]
      : [
          [0, 1],
          [1, 0],
          [1, 2],
          [2, 1],
          [3, 1],
          [4, 1],
        ][j];
    return {
      id: String(j),
      position: mobile
        ? {
            x: services ? (pos[1] ? 105 : -105) : (pos[1] - 1) * 105,
            y: (services && pos[1] ? pos[0] + 1 : pos[0]) * 145,
          }
        : { x: pos[0] * 228, y: pos[1] * 130 },
      sourcePosition: mobile ? Position.Bottom : Position.Right,
      targetPosition: mobile ? Position.Top : Position.Left,
      style: {
        width: 184,
        borderRadius: 10,
        borderColor:
          chosen === j ? "#0d9488" : services && affected.has(j) ? "#ef4444" : "var(--line)",
        color: "var(--text)",
        background: "var(--surface)",
      },
      data: {
        label: (
          <button
            className="stack"
            onClick={() => {
              choose(j);
            }}
          >
            <span className="row">
              <Icon size={17} />
              {name}
            </span>
            {services ? (
              <Badge tone={affected.has(j) ? "red" : "green"}>
                {affected.has(j) ? tr("Afectado") : tr("Disponible")}
              </Badge>
            ) : (
              <Badge tone={status.tone}>
                AG0{j + 1} · {status.name}
              </Badge>
            )}
          </button>
        ),
      },
    };
  });
  const edges = pairs.map(([a, b]) => ({
    id: String(a) + "-" + String(b),
    source: String(a),
    target: String(b),
    animated: !services && chosen >= 0 && [a, b].includes(chosen),
    markerEnd: { type: MarkerType.ArrowClosed },
    style: {
      strokeWidth: 2,
      stroke: [a, b].includes(chosen)
        ? "#0d9488"
        : services && affected.has(a) && affected.has(b)
          ? "#ef4444"
          : "#818cf8",
    },
  }));
  const event = i?.events.findLast((v) => v.step === [1, 2, 2, 3, 4, 8][chosen]);
  return (
    <Panel
      name={services ? tr("Mapa de dependencias") : tr("Flujo de investigación")}
      extra={
        !incident && (
          <Select
            label={services ? tr("Servicio") : tr("Incidente")}
            value={index}
            onChange={set}
            options={services ? items.map((v) => v[0]) : list.map((v) => v.id + " · " + title(v))}
          />
        )
      }
    >
      <div className="graph-list">
        {names.map((name, j) => (
          <button
            className="btn"
            key={j}
            onClick={() => {
              choose(j);
            }}
          >
            {name}
          </button>
        ))}
      </div>
      <div className="flow">
        <ReactFlow
          key={String(s) + String(mobile)}
          colorMode={dark ? "dark" : "light"}
          nodes={nodes}
          edges={edges}
          fitView
          nodesConnectable={false}
          nodesDraggable={false}
          minZoom={0.15}
          onNodeClick={(_, n) => {
            choose(Number(n.id));
          }}
        >
          <Controls showInteractive={false} />
          <Background />
          <MiniMap nodeColor="#818cf8" pannable zoomable />
        </ReactFlow>
      </div>
      {chosen >= 0 && (
        <Modal
          title={names[chosen]}
          drawer
          close={() => {
            choose(-1);
          }}
        >
          {services ? (
            <>
              <p>{items[s][4]}</p>
              {pairs
                .filter((p) => p.includes(chosen))
                .map(([a, b]) => (
                  <p key={b}>
                    {names[a]} → {names[b]}
                  </p>
                ))}
            </>
          ) : (
            <>
              <h2>
                AG0{chosen + 1} · {agentTasks()[chosen]}
              </h2>
              <p>{agentState(i ? [i] : [], chosen).name}</p>
              <code>
                {["Workflow", "Logs", "Capacity", "Runbook", "Sandbox", "Health"][chosen]}
              </code>
              {event && i ? (
                <>
                  <p>{date(event.at)}</p>
                  <code>
                    EV-{i.id}-{i.events.indexOf(event)}
                  </code>
                  <p>
                    {
                      [
                        title(i),
                        items[s][2],
                        items[s][4],
                        items[s][3],
                        i.events.findLast((e) => [4, 5, 14].includes(e.step))?.step === 14
                          ? "API 503"
                          : i.events.some((e) => e.step === 5)
                            ? "3/3 PASS"
                            : "—",
                        i.events.some((e) => e.step === 9) ? "API 200" : "—",
                      ][chosen]
                    }
                  </p>
                </>
              ) : (
                tr("Sin ejecución")
              )}
              {chosen === 1 && i?.s === 0 && <DependencyTrace />}
            </>
          )}
        </Modal>
      )}
    </Panel>
  );
}
