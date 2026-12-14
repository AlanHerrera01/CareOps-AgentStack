import { useState } from "react";
import { Link } from "react-router-dom";
import { CalendarX2, Printer } from "lucide-react";
import { useOps } from "@/hooks/useOps";
import { stage, catalog, profile, center, severity } from "@/services/demo/model";
import { tr } from "@/lib/text";
import { Panel, Modal, Status } from "@/components/shared";
import { Button } from "@/components/ui/button";
import { Actions } from "../recovery/Workflow";
export default function Simulator() {
  const { rows, inject, role, reset } = useOps(),
    [confirm, set] = useState(false);
  return (
    <>
      <div className="between">
        <h2>{center()}</h2>
        {role < 2 && (
          <button
            className="btn"
            onClick={() => {
              set(true);
            }}
          >
            {tr("Reiniciar prueba")}
          </button>
        )}
      </div>
      <div className="columns">
        {[CalendarX2, Printer].map((Icon, s) => {
          const i = rows.find((v) => v.s === s && stage(v) !== 12),
            [people, rooms, level, alt] = profile(s);
          return (
            <Panel key={s} name={catalog()[s][1]} extra={<Icon />}>
              <p>
                {catalog()[s][2]} · {catalog()[s][4]}
              </p>
              <strong>{people}</strong>
              <p>
                {tr("Personas potencialmente afectadas")} · {rooms} {tr("consultorios")}
              </p>
              <p>
                {tr("Prioridad")} {severity()[level]} ·{" "}
                {alt ? catalog()[s][5] : tr("Sin alternativa")}
              </p>
              {i ? (
                <>
                  <Status i={i} />
                  <Link to={"/incidents/" + i.id}>
                    {tr("Abrir incidente")} {i.id} →
                  </Link>
                  <Actions i={i} />
                </>
              ) : (
                role < 2 && (
                  <Button
                    onClick={() => {
                      inject(s);
                    }}
                  >
                    {tr("Inyectar incidente")}
                  </Button>
                )
              )}
            </Panel>
          );
        })}
      </div>
      <div className="row">
        <Link className="btn" to="/impact">
          {tr("Comparar impacto")}
        </Link>
        <Link className="btn" to="/agents">
          {tr("Consultar agentes")}
        </Link>
        <Link className="btn" to="/audit">
          {tr("Consultar auditoría")}
        </Link>
      </div>
      {confirm && (
        <Modal
          title={tr("¿Restablecer los datos de la sesión?")}
          close={() => {
            set(false);
          }}
        >
          <Button
            onClick={() => {
              reset();
              set(false);
            }}
          >
            {tr("Reiniciar prueba")}
          </Button>
        </Modal>
      )}
    </>
  );
}
