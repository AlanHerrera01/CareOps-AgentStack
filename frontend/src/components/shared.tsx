import { Dialog } from "radix-ui";
import { X, TriangleAlert, ArrowDown, ArrowUp, Minus, Inbox } from "lucide-react";
import { useState, type ReactNode } from "react";
import { tr } from "@/lib/text";
import { severity, states, stage, profile, type Incident, roles } from "@/services/demo/model";
import { useOps } from "@/hooks/useOps";
export function Panel({
  name,
  extra,
  children,
}: {
  name?: ReactNode;
  extra?: ReactNode;
  children: ReactNode;
}) {
  return (
    <section className="panel">
      {name && (
        <div className="between heading">
          <h2>{name}</h2>
          {extra}
        </div>
      )}
      {children}
    </section>
  );
}
export function Empty() {
  return (
    <p className="empty">
      <Inbox />
      {tr("Sin resultados")}
    </p>
  );
}
export function Badge({ children, tone = "blue" }: { children: ReactNode; tone?: string }) {
  return <span className={"badge " + tone}>{children}</span>;
}
export function Level({ i }: { i: Incident }) {
  const n = profile(i.s)[2],
    Icon = [TriangleAlert, ArrowUp, Minus, ArrowDown][n];
  return (
    <Badge tone={["red", "orange", "blue", "green"][n]}>
      <Icon size={13} />
      {severity()[n]}
    </Badge>
  );
}
export function Status({ i }: { i: Incident }) {
  const k = stage(i);
  return (
    <Badge
      tone={k > 12 ? "red" : k >= 8 ? "green" : k === 6 ? "orange" : k === 2 ? "purple" : "blue"}
    >
      <span className="dot" />
      {states()[k]}
    </Badge>
  );
}
export function Select({
  label,
  value,
  options,
  onChange,
}: {
  label: string;
  value: number;
  options: string[];
  onChange: (n: number) => void;
}) {
  return (
    <select
      aria-label={label}
      title={label}
      value={value}
      onChange={(e) => {
        onChange(Number(e.target.value));
      }}
    >
      {options.map((o, j) => (
        <option key={j} value={j}>
          {o}
        </option>
      ))}
    </select>
  );
}
export function Role() {
  const { role, setRole } = useOps();
  return (
    <label className="row">
      {tr("Perfil de prueba")}
      <Select label={tr("Perfil de prueba")} options={roles()} value={role} onChange={setRole} />
    </label>
  );
}
export function Modal({
  title,
  close,
  children,
  drawer = false,
}: {
  title: string;
  close: () => void;
  children: ReactNode;
  drawer?: boolean;
}) {
  return (
    <Dialog.Root
      open
      onOpenChange={(open) => {
        if (!open) close();
      }}
    >
      <Dialog.Portal>
        <Dialog.Overlay className="shade" />
        <Dialog.Content className={drawer ? "modal drawer" : "modal"} aria-describedby={undefined}>
          <div className="between">
            <Dialog.Title>{title}</Dialog.Title>
            <Dialog.Close className="icon" aria-label={tr("Cerrar")}>
              <X />
            </Dialog.Close>
          </div>
          {children}
        </Dialog.Content>
      </Dialog.Portal>
    </Dialog.Root>
  );
}
export function Tabs({ list, children }: { list: string[]; children: ReactNode[] }) {
  const [tab, set] = useState(0);
  return (
    <>
      <div className="tabs">
        {list.map((v, j) => (
          <button
            key={v}
            aria-pressed={j === tab}
            onClick={() => {
              set(j);
            }}
          >
            {v}
          </button>
        ))}
      </div>
      {children[tab]}
    </>
  );
}
