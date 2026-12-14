import {
  Area,
  AreaChart,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  XAxis,
  YAxis,
} from "recharts";
import { Panel } from "@/components/shared";
import { severity } from "@/services/demo/model";
import { tr } from "@/lib/text";
export default function Trends({
  series,
  levels,
}: {
  series: { time: string; count: number; resolved: number }[];
  levels: number[];
}) {
  const total = levels.reduce((a, b) => a + b, 0),
    colors = ["#ef4444", "#f59e0b", "#3b82f6", "#14b8a6"];
  const names = [tr("Detectados"), tr("Resueltos")];
  return (
    <>
      <Panel
        name={tr("Tendencia de incidentes")}
        extra={
          <div className="row legend">
            {names.map((name, j) => (
              <span className="row" key={name}>
                <i style={{ background: j ? "#818cf8" : "#0d9488" }} />
                {name}
              </span>
            ))}
          </div>
        }
      >
        <div
          className="plot"
          role="img"
          aria-label={series
            .map(
              (v) =>
                v.time +
                " " +
                names[0] +
                " " +
                String(v.count) +
                " " +
                names[1] +
                " " +
                String(v.resolved),
            )
            .join(", ")}
        >
          <ResponsiveContainer width="100%" height="100%" minWidth={0}>
            <AreaChart data={series} margin={{ right: 15, top: 10, bottom: 0 }}>
              <defs>
                <linearGradient id="a" x1="0" y1="0" x2="0" y2="1">
                  <stop stopColor="#14b8a6" stopOpacity=".24" />
                  <stop offset="1" stopColor="#14b8a6" stopOpacity=".01" />
                </linearGradient>
              </defs>
              <CartesianGrid vertical={false} stroke="var(--line)" strokeDasharray="4 4" />
              <XAxis
                dataKey="time"
                interval="preserveStartEnd"
                minTickGap={35}
                tickMargin={9}
                axisLine={false}
                tickLine={false}
              />
              <YAxis width={32} allowDecimals={false} axisLine={false} tickLine={false} />
              <Tooltip
                contentStyle={{ background: "var(--surface)", borderColor: "var(--line)" }}
              />
              <Area
                isAnimationActive={false}
                type="monotone"
                dataKey="count"
                name={names[0]}
                stroke="#0d9488"
                fill="url(#a)"
                strokeWidth={2.5}
              />
              <Area
                isAnimationActive={false}
                type="monotone"
                dataKey="resolved"
                name={names[1]}
                stroke="#818cf8"
                strokeDasharray="5 4"
                fill="none"
                strokeWidth={2}
              />
            </AreaChart>
          </ResponsiveContainer>
        </div>
      </Panel>
      <Panel name={tr("Incidentes por severidad")}>
        <div className="distribution">
          <svg viewBox="0 0 120 120" aria-hidden>
            <circle cx="60" cy="60" r="50" stroke="var(--line)" fill="none" strokeWidth="14" />
            {levels.map(
              (n, j) =>
                n > 0 && (
                  <circle
                    key={j}
                    cx="60"
                    cy="60"
                    r="50"
                    pathLength="100"
                    fill="none"
                    strokeWidth="14"
                    stroke={colors[j]}
                    strokeDasharray={String(Math.max(0.2, (n / total) * 100 - 0.8)) + " 100"}
                    strokeDashoffset={
                      (-levels.slice(0, j).reduce((a, b) => a + b, 0) * 100) / total
                    }
                    transform="rotate(-90 60 60)"
                  />
                ),
            )}
            <text
              x="60"
              y="62"
              textAnchor="middle"
              fill="currentColor"
              fontWeight="650"
              fontSize="26"
            >
              {total}
            </text>
            <text x="60" y="77" textAnchor="middle" fill="var(--subtext)" fontSize="10">
              {tr("Activos")}
            </text>
          </svg>
          <div>
            {levels.map((n, j) => (
              <div className="between" key={j}>
                <span className="row">
                  <i className="dot" style={{ background: colors[j] }} />
                  {severity()[j]}
                </span>
                <b>{n}</b>
              </div>
            ))}
          </div>
        </div>
      </Panel>
    </>
  );
}
