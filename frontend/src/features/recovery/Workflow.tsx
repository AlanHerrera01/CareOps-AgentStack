import { useState } from "react";
import { Link } from "react-router-dom";
import { z } from "zod";
import { Button } from "@/components/ui/button";
import { Modal, Panel, Select, Status, Level } from "@/components/shared";
import { useOps } from "@/hooks/useOps";
import {
  expiry,
  actors,
  actions,
  catalog,
  stage,
  last,
  possible,
  states,
  title,
  type Incident,
} from "@/services/demo/model";
import { tr, date } from "@/lib/text";
export function Plan({ i }: { i: Incident }) {
  const [service, , cause, fix] = catalog()[i.s];
  return (
    <div className="stack">
      <h2>{fix}</h2>
      <p>
        {service} · {cause}
      </p>
      <p>{tr("Riesgo de interrupción breve de sesiones. Reversión al último snapshot estable.")}</p>
      <p>
        {tr("Validación aislada")} ·{" "}
        {stage(i) >= 5 && stage(i) <= 12
          ? tr("Superada")
          : stage(i) === 14
            ? tr("Fallida")
            : tr("Pendiente")}
      </p>
    </div>
  );
}
export function Actions({ i }: { i: Incident }) {
  const { move, role, now } = useOps(),
    [modal, set] = useState(0),
    [note, write] = useState(""),
    [checked, check] = useState(false);
  const k = stage(i),
    opts = possible(i, role, now);
  const close = () => {
    set(0);
    write("");
    check(false);
  };
  const submit = (n: number) => {
    move(i.id, n, note.trim());
    close();
  };
  const label = (n: number) =>
    n === 13
      ? tr("Rechazar")
      : n === 14
        ? tr("Probar escenario de fallo")
        : n === 15
          ? tr("Escalar")
          : n === 16
            ? tr("Solicitar cambios")
            : actions()[k];
  return (
    <div className="row">
      {opts.map((n, j) => (
        <Button
          size="lg"
          key={n}
          variant={j || n === 13 ? "outline" : "default"}
          onClick={() => {
            if ([7, 8, 10, 13, 16].includes(n)) set(n);
            else submit(n);
          }}
        >
          {label(n)}
        </Button>
      ))}
      {k === 6 && role !== 1 && <p>{tr("Aprobación exclusiva de Técnico TI")}</p>}
      {k === 6 && now >= expiry(last(i)) && <p>{tr("Solicitud vencida. Solicita cambios.")}</p>}
      {k === 9 && role !== 2 && <p>{tr("Cambia a Coordinador operativo para confirmar.")}</p>}
      {modal !== 0 && (
        <Modal title={label(modal)} close={close}>
          <Plan i={i} />
          {[13, 16, 10].includes(modal) && (
            <label>
              {modal === 10 ? tr("Observaciones sintéticas") : tr("Motivo")}
              <textarea
                value={note}
                maxLength={200}
                onChange={(e) => {
                  write(e.target.value);
                }}
              />
            </label>
          )}
          {modal !== 13 && modal !== 16 && (
            <label className="row">
              <input
                type="checkbox"
                checked={checked}
                onChange={(e) => {
                  check(e.target.checked);
                }}
              />
              {modal === 10
                ? tr("Confirmo que el servicio y el proceso están restablecidos")
                : tr("Confirmo el cambio en el entorno de prueba")}
            </label>
          )}
          <Button
            disabled={
              !opts.includes(modal) ||
              ([13, 16].includes(modal)
                ? !z.string().trim().min(1).max(200).safeParse(note).success
                : !checked)
            }
            onClick={() => {
              submit(modal);
            }}
          >
            {label(modal)}
          </Button>
        </Modal>
      )}
    </div>
  );
}
export function Logs({ i }: { i: Incident }) {
  const [q, set] = useState(""),
    [type, filter] = useState(0);
  const lines = i.events.map((e, j) => [
    date(e.at),
    "EV-" + i.id + "-" + String(j),
    e.step === 14 ? "ERROR" : "INFO",
    states()[e.step],
    e.step === 2
      ? catalog()[i.s][2]
      : e.step === 5 || e.step === 9
        ? "API 200 · DB OK · 3/3 PASS"
        : e.step === 14
          ? "API 503"
          : e.note,
  ]);
  return (
    <>
      <div className="row">
        <input
          aria-label={tr("Buscar en logs")}
          placeholder={tr("Buscar en logs…")}
          value={q}
          onChange={(e) => {
            set(e.target.value);
          }}
        />
        <Select
          label={tr("Nivel")}
          value={type}
          onChange={filter}
          options={[tr("Todos"), "INFO", "ERROR"]}
        />
      </div>
      <pre>
        {lines
          .filter(
            (l) =>
              (!type || l[2] === (type === 1 ? "INFO" : "ERROR")) &&
              l.join(" ").toLowerCase().includes(q.toLowerCase()),
          )
          .map((l) => l.join("  "))
          .join("\n") || tr("Sin resultados")}
      </pre>
    </>
  );
}
export function Lab({ i, embedded = false }: { i: Incident; embedded?: boolean }) {
  const k = stage(i);
  return (
    <Panel name={"Sandbox · " + i.id} extra={<Status i={i} />}>
      <Plan i={i} />
      <p>{tr("Prueba local · Datos sintéticos · Sin cambios en producción")}</p>
      <div className="pipeline">
        {[
          tr("Servicio afectado"),
          tr("Entorno aislado"),
          tr("Reproducir fallo"),
          tr("Aplicar solución"),
          tr("Pruebas"),
          tr("Resultado"),
        ].map((v, j) => (
          <span
            className={(k > 4 && k <= 12) || (k === 4 && j < 4) || j === 0 ? "passed" : ""}
            key={v}
          >
            {v}
          </span>
        ))}
      </div>
      <p>
        {k === 3
          ? tr("Preparando")
          : k === 4
            ? tr("En ejecución")
            : k === 12
              ? tr("Destruido")
              : k >= 5 && k <= 11
                ? "API · DB · Health · 3/3 · 42 s"
                : k === 14
                  ? "API 503 · 12 s"
                  : "—"}
      </p>
      <Logs i={i} />
      {!embedded && <Actions i={i} />}
    </Panel>
  );
}
export function Request({ i, embedded = false }: { i: Incident; embedded?: boolean }) {
  const e = i.events.findLast((v) => v.step === 6);
  return (
    <Panel
      name={
        <Link to={"/incidents/" + i.id}>
          {i.id} · {title(i)}
        </Link>
      }
      extra={<Level i={i} />}
    >
      <Status i={i} />
      <Plan i={i} />
      {e && (
        <p>
          {actors[e.role]} · {tr("Expira")} {date(expiry(e))}
        </p>
      )}
      <Logs i={i} />
      {!embedded && stage(i) === 6 && <Actions i={i} />}
    </Panel>
  );
}
