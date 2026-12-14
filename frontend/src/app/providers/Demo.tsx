import { useState, useEffect, type ReactNode } from "react";
import { Context } from "@/hooks/useOps";
import { seed, advance, create, active, states, type Incident } from "@/services/demo/model";
import { tr } from "@/lib/text";
const key = "careops.demo.v2";
function load() {
  try {
    const raw = sessionStorage.getItem(key);
    if (raw) return JSON.parse(raw) as Incident[];
  } catch {
    /* no persistent storage */
  }
  return seed(Date.now());
}
export function Demo({ children }: { children: ReactNode }) {
  const [ttl, policy] = useState(() => Number(sessionStorage.getItem("careops.ttl") ?? 60));
  const [rows, update] = useState(load),
    [role, setRole] = useState(() => Number(sessionStorage.getItem("role") ?? 1)),
    [dark, theme] = useState(() => localStorage.getItem("theme") === "dark"),
    [now, time] = useState(Date.now),
    [toast, notify] = useState("");
  useEffect(() => {
    const id = setInterval(() => {
      time(Date.now());
    }, 10000);
    return () => {
      clearInterval(id);
    };
  }, []);
  useEffect(() => {
    sessionStorage.setItem(key, JSON.stringify(rows));
    sessionStorage.setItem("role", String(role));
  }, [rows, role]);
  useEffect(() => {
    document.documentElement.classList.toggle("dark", dark);
    localStorage.setItem("theme", dark ? "dark" : "light");
  }, [dark]);
  useEffect(() => {
    if (toast) {
      const id = setTimeout(() => {
        notify("");
      }, 2500);
      return () => {
        clearTimeout(id);
      };
    }
  }, [toast]);
  return (
    <Context.Provider
      value={{
        rows,
        ttl,
        setTTL: (v) => {
          if (role === 0) {
            policy(v);
            sessionStorage.setItem("careops.ttl", String(v));
          }
        },
        now,
        role,
        dark,
        setRole,
        toggle: () => {
          theme(!dark);
        },
        inject: (s, title) => {
          const at = Date.now();
          time(at);
          update((old) =>
            old.some((i) => active(i) && i.s === s) || role > 1
              ? old
              : [create(Number(old[0].id.slice(4)) + 1, s, at, 1, 0, title, role), ...old],
          );
          notify(tr("Incidente registrado"));
        },
        move: (id, k, note) => {
          const at = Date.now();
          time(at);
          update((old) => old.map((i) => (i.id === id ? advance(i, role, k, at, note, ttl) : i)));
          notify(states()[k]);
        },
        reset: () => {
          update(seed(Date.now()));
          policy(60);
          sessionStorage.removeItem("careops.ttl");
          setRole(1);
          notify(tr("Demo reiniciada"));
        },
      }}
    >
      {children}
      <div role="status" className={toast ? "toast" : ""}>
        {toast}
      </div>
    </Context.Provider>
  );
}
