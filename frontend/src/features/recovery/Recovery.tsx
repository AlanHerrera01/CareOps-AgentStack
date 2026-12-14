import { useState } from "react";
import { useSearchParams, Link } from "react-router-dom";
import { useOps } from "@/hooks/useOps";
import { active, stage, title } from "@/services/demo/model";
import { Select, Empty } from "@/components/shared";
import { Lab, Request } from "./Workflow";
import { tr } from "@/lib/text";
export default function Recovery({ approval = false }: { approval?: boolean }) {
  const { rows } = useOps(),
    [params] = useSearchParams(),
    list = rows.filter(active),
    [idx, set] = useState(() =>
      Math.max(
        0,
        list.findIndex((i) => i.id === params.get("id")),
      ),
    );
  const requests = rows.filter((i) => i.events.some((e) => e.step === 6));
  if (approval)
    return (
      <>
        <h2>{tr("Pendientes")}</h2>
        {!requests.some((i) => stage(i) === 6) && <Empty />}
        {requests
          .filter((i) => stage(i) === 6)
          .map((i) => (
            <Request key={i.id} i={i} />
          ))}
        <h2>{tr("Historial")}</h2>
        {requests
          .filter((i) => stage(i) !== 6)
          .slice(0, 10)
          .map((i) => (
            <Link key={i.id} to={"/incidents/" + i.id}>
              {i.id} · {title(i)}
            </Link>
          ))}
      </>
    );
  const i = list.at(idx) ?? list.at(0);
  return i ? (
    <>
      <Select
        label={tr("Incidente")}
        value={list.indexOf(i)}
        options={list.map((v) => v.id + " · " + title(v))}
        onChange={set}
      />
      <Lab key={i.id} i={i} />
      <Link to={"/incidents/" + i.id}>{tr("Ver incidente")}</Link>
    </>
  ) : (
    <Empty />
  );
}
