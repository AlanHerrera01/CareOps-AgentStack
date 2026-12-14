import { Link } from "react-router-dom";
import { Panel, Empty } from "@/components/shared";
import {
  actions,
  active,
  catalog,
  minutes,
  profile,
  stage,
  type Incident,
} from "@/services/demo/model";
import { tr, number } from "@/lib/text";
export function Breakdown({ data, now }: { data: Incident[]; now: number }) {
  const incidents = data.filter(active).sort((a, b) => profile(b.s)[0] - profile(a.s)[0]);
  const max = Math.max(1, ...incidents.map((i) => profile(i.s)[0]));
  const recovered = catalog().flatMap(([name], s) => {
    const list = data.filter((i) => !active(i) && i.s === s);
    return list.length
      ? [{ name, average: list.reduce((v, i) => v + minutes(i, now), 0) / list.length }]
      : [];
  });
  return (
    <div className="columns">
      <Panel name={tr("Impacto humano por servicio")}>
        {!incidents.length && <Empty />}
        {incidents.map((i) => (
          <div key={i.id}>
            <div className="between">
              <Link to={"/incidents/" + i.id}>{catalog()[i.s][0]}</Link>
              <b>{profile(i.s)[0]}</b>
            </div>
            <progress max={max} value={profile(i.s)[0]} aria-label={catalog()[i.s][0]} />
            <small>
              {tr("Próxima acción")} · {actions()[stage(i)]}
            </small>
          </div>
        ))}
      </Panel>
      <Panel name={tr("Tiempo medio de recuperación")}>
        {!recovered.length && <Empty />}
        {recovered.map((v) => (
          <div key={v.name} className="between item">
            {v.name}
            <b>{number(v.average)} min</b>
          </div>
        ))}
      </Panel>
    </div>
  );
}
