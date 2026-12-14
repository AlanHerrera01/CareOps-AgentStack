import { Link } from "react-router-dom";
import { Panel, Role, Badge, Select } from "@/components/shared";
import { Language } from "@/app/layouts/Shell";
import { useOps } from "@/hooks/useOps";
import { actors, roles, center } from "@/services/demo/model";
import { tr } from "@/lib/text";
export default function Settings() {
  const { role, toggle, ttl, setTTL } = useOps();
  return (
    <div className="columns">
      <Panel name={tr("Perfil y preferencias")}>
        <h2>{actors[role]}</h2>
        <Role />
        <Language />
        <button className="btn" onClick={toggle}>
          {tr("Cambiar tema")}
        </button>
        <Link to="/services">
          {center()} · {tr("Servicios")}
        </Link>
      </Panel>
      <Panel name={tr("Usuarios y roles")}>
        {actors.map((v, j) => (
          <p key={v}>
            {v} · {roles()[j]}
          </p>
        ))}
        <small>{tr("Perfiles ficticios sin autenticación")}</small>
      </Panel>
      <Panel name={tr("Políticas de recuperación")}>
        <p>{tr("Validación aislada y doble verificación obligatoria")}</p>
        <label className="row">
          {tr("Vigencia de nuevas solicitudes")}
          {role === 0 ? (
            <Select
              label={tr("Vigencia")}
              options={["15 min", "30 min", "60 min"]}
              value={[15, 30, 60].indexOf(ttl)}
              onChange={(j) => {
                setTTL([15, 30, 60][j]);
              }}
            />
          ) : (
            <b>{ttl} min</b>
          )}
        </label>
        <a href="/api-status" target="_blank" rel="noreferrer">
          API · Health
        </a>
      </Panel>
      <Panel name={tr("Proveedores IA e integraciones")}>
        {[
          "Amazon EC2",
          "Amazon DynamoDB",
          "Amazon S3",
          "Amazon CloudWatch",
          "Amazon Bedrock",
          "AWS IAM",
        ].map((v) => (
          <div className="between item" key={v}>
            {v}
            <Badge tone={v.includes("Bedrock") ? "red" : "blue"}>
              {v.includes("Bedrock") ? tr("No disponible · Cuenta bloqueada") : tr("Prevista")}
            </Badge>
          </div>
        ))}
      </Panel>
    </div>
  );
}
