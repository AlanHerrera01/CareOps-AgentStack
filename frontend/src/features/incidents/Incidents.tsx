import { useState } from "react";
import { Link } from "react-router-dom";
import { z } from "zod";
import { useOps } from "@/hooks/useOps";
import {
  catalog,
  active,
  profile,
  actors,
  last,
  title,
  minutes,
  severity,
  stage,
  states,
} from "@/services/demo/model";
import { tr } from "@/lib/text";
import { Panel, Level, Status, Select, Modal, Empty } from "@/components/shared";
import { Button } from "@/components/ui/button";
export default function Incidents() {
  const { rows, now, inject, role } = useOps(),
    [q, set] = useState(""),
    [sev, filter] = useState(0),
    [status, change] = useState(0),
    [sort, order] = useState(0),
    [page, go] = useState(0),
    [adding, show] = useState(false),
    [s, pick] = useState(0),
    [name, type] = useState(""),
    [selected, select] = useState<string[]>([]);
  const list = rows
    .filter(
      (i) =>
        (i.id + title(i) + catalog()[i.s][0]).toLowerCase().includes(q.toLowerCase()) &&
        (!sev || profile(i.s)[2] === sev - 1) &&
        (!status || stage(i) === status - 1),
    )
    .sort((a, b) =>
      sort === 1
        ? profile(a.s)[2] - profile(b.s)[2]
        : sort === 2
          ? profile(b.s)[0] - profile(a.s)[0]
          : 0,
    );
  const available = catalog()
    .map((v, j) => ({ name: v[0], j }))
    .filter((v) => !rows.some((i) => active(i) && i.s === v.j));
  return (
    <Panel>
      <div className="between">
        <input
          aria-label={tr("Buscar")}
          placeholder={tr("Buscar incidente…")}
          value={q}
          onChange={(e) => {
            set(e.target.value);
            go(0);
          }}
        />
        <Select
          label={tr("Severidad")}
          options={[tr("Severidad"), ...severity()]}
          value={sev}
          onChange={(v) => {
            filter(v);
            go(0);
          }}
        />
        <Select
          label={tr("Estado")}
          options={[tr("Estado"), ...states()]}
          value={status}
          onChange={(v) => {
            change(v);
            go(0);
          }}
        />
        <Select
          label={tr("Orden")}
          value={sort}
          onChange={order}
          options={[tr("Recientes"), tr("Severidad"), tr("Impacto")]}
        />
        {role < 2 && available.length > 0 && (
          <Button
            onClick={() => {
              show(true);
            }}
          >
            {tr("Registrar incidente")}
          </Button>
        )}
      </div>
      <div className="scroll">
        <table>
          <thead>
            <tr>
              {[
                "",
                tr("Incidente"),
                tr("Servicio"),
                tr("Severidad"),
                tr("Impacto"),
                tr("Estado"),
                tr("Tiempo"),
                tr("Responsable"),
                tr("Acciones"),
              ].map((v) => (
                <th key={v}>{v}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {list.slice(page * 10, page * 10 + 10).map((i) => (
              <tr key={i.id}>
                <td>
                  <input
                    type="checkbox"
                    aria-label={i.id}
                    checked={selected.includes(i.id)}
                    onChange={(e) => {
                      select(
                        e.target.checked ? [...selected, i.id] : selected.filter((v) => v !== i.id),
                      );
                    }}
                  />
                </td>
                <td>
                  <Link to={"/incidents/" + i.id}>
                    {title(i)}
                    <small>{i.id}</small>
                  </Link>
                </td>
                <td>
                  {catalog()[i.s][0]}
                  <small>Bogotá</small>
                </td>
                <td>
                  <Level i={i} />
                </td>
                <td>{profile(i.s)[0]}</td>
                <td>
                  <Status i={i} />
                </td>
                <td>{minutes(i, now)} min</td>
                <td>{actors[last(i).role]}</td>
                <td>
                  <Link to={"/incidents/" + i.id}>{tr("Revisar")}</Link>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      {!list.length && <Empty />}
      <div className="between">
        <p>
          {selected.length} {tr("seleccionados")} · {list.length} {tr("resultados")}
        </p>
        <div className="row">
          <button
            className="btn"
            aria-label={tr("Anterior")}
            disabled={!page}
            onClick={() => {
              go(page - 1);
            }}
          >
            ←
          </button>
          {page + 1}
          <button
            className="btn"
            aria-label={tr("Siguiente")}
            disabled={list.length <= (page + 1) * 10}
            onClick={() => {
              go(page + 1);
            }}
          >
            →
          </button>
        </div>
      </div>
      {adding && (
        <Modal
          title={tr("Registrar incidente")}
          close={() => {
            show(false);
          }}
        >
          <Select
            label={tr("Servicio")}
            options={available.map((v) => v.name)}
            value={s}
            onChange={pick}
          />
          <label>
            {tr("Nombre ficticio")}
            <input
              value={name}
              maxLength={80}
              onChange={(e) => {
                type(e.target.value);
              }}
            />
          </label>
          <Button
            disabled={!z.string().trim().min(3).max(80).safeParse(name).success}
            onClick={() => {
              inject(available[s].j, name.trim());
              type("");
              pick(0);
              set("");
              filter(0);
              change(0);
              go(0);
              order(0);
              show(false);
            }}
          >
            {tr("Guardar")}
          </Button>
        </Modal>
      )}
    </Panel>
  );
}
