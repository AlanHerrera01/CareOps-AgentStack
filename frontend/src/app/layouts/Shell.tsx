import { Link, NavLink, Outlet, useLocation } from "react-router-dom";
import { useEffect, useState, Fragment, Suspense } from "react";
import {
  PanelLeft,
  Hospital,
  ChevronDown,
  Search,
  Bell,
  Sun,
  Moon,
  Languages,
  LogOut,
  FlaskConical,
  ChevronRight,
  Menu,
} from "lucide-react";
import { labels, paths, icons } from "../router/routes";
import { useOps } from "@/hooks/useOps";
import { active, actors, center, roles, stage, title } from "@/services/demo/model";
import { Modal, Role } from "@/components/shared";
import { tr, switchLanguage } from "@/lib/text";
import i18n from "@/lib/i18n";
import { useHealthCheck } from "@/hooks/use-health-check";
export function Brand() {
  return (
    <div className="brand">
      <img src="/favicon.svg" alt="" width="33" height="38" />
      CareOps <span>AI</span>
    </div>
  );
}
export function Banner() {
  return (
    <div className="banner">
      <FlaskConical size={14} />
      {tr("ENTORNO DE PRUEBA · DATOS SINTÉTICOS")}
    </div>
  );
}
export function Language() {
  return (
    <button className="row language" aria-label={tr("Cambiar idioma")} onClick={switchLanguage}>
      <Languages size={17} />
      {i18n.language.toUpperCase()}
    </button>
  );
}
export function Shell() {
  const { rows, role, dark, toggle } = useOps(),
    [small, shrink] = useState(false),
    [pop, show] = useState(""),
    [q, search] = useState("");
  const health = useHealthCheck();
  const path = useLocation().pathname.split("/"),
    index = paths.indexOf(path[1]),
    open = rows.filter(active),
    pending = open.filter((i) => stage(i) === 6);
  useEffect(() => {
    function key(e: KeyboardEvent) {
      if ((e.ctrlKey || e.metaKey) && e.key === "k") {
        e.preventDefault();
        show("search");
      }
    }
    window.addEventListener("keydown", key);
    return () => {
      window.removeEventListener("keydown", key);
    };
  }, []);
  const close = () => {
    show("");
    search("");
  };
  const nav = (
    <nav>
      {paths.map((p, j) => {
        const Icon = icons[j],
          count = j === 1 ? open.length : j === 7 ? pending.length : 0;
        return (
          <Fragment key={p}>
            {[0, 6, 9].includes(j) && (
              <h3>{j === 0 ? tr("Operaciones") : j === 6 ? tr("Recuperación") : tr("Gestión")}</h3>
            )}
            <NavLink to={"/" + p} title={labels()[j]} aria-label={labels()[j]} onClick={close}>
              <Icon />
              <span>{labels()[j]}</span>
              {count > 0 && <b>{count}</b>}
            </NavLink>
          </Fragment>
        );
      })}
    </nav>
  );
  const match = (v: string) => v.toLowerCase().includes(q.toLowerCase());
  const serverOnline = health.state.status === "online";
  const serverLabel =
    health.state.status === "loading"
      ? tr("Conectando al servidor…")
      : serverOnline
        ? tr("Servidor conectado")
        : tr("Servidor no conectado");
  return (
    <div className={small ? "shell compact" : "shell"}>
      <a className="skip" href="#main">
        {tr("Ir al contenido")}
      </a>
      <aside>
        <Brand />
        {nav}
        <div className="system">
          <span className={"dot " + (open.length ? "warn" : "")} />
          <span>{open.length ? tr("Sistema degradado") : tr("Sistema operativo")}</span>
        </div>
        <div className="system" title={serverLabel}>
          <span
            className={"dot " + (health.state.status === "loading" ? "" : serverOnline ? "" : "warn")}
            style={serverOnline ? { background: "var(--success)" } : undefined}
          />
          <span>{serverLabel}</span>
        </div>
      </aside>
      <div className="workspace">
        <header>
          <button
            aria-label={tr("Navegación")}
            className="icon desktop"
            onClick={() => {
              shrink(!small);
            }}
          >
            <PanelLeft />
          </button>
          <button
            className="icon mobile"
            aria-label={tr("Menú")}
            onClick={() => {
              show("nav");
            }}
          >
            <Menu />
          </button>
          <button
            className="row hospital"
            onClick={() => {
              show("center");
            }}
          >
            <Hospital />
            {center()}
            <ChevronDown size={14} />
          </button>
          <button
            className="search"
            aria-label={tr("Buscar")}
            onClick={() => {
              show("search");
            }}
          >
            <Search size={17} />
            <span>{tr("Buscar…")}</span>
            <kbd>Ctrl K</kbd>
          </button>
          <Language />
          <button className="icon" aria-label={tr("Cambiar tema")} onClick={toggle}>
            {dark ? <Sun /> : <Moon />}
          </button>
          <button
            className="icon bell"
            aria-label={tr("Notificaciones")}
            onClick={() => {
              show("bell");
            }}
          >
            <Bell />
            {pending.length > 0 && <i />}
          </button>
          <button
            className="row user"
            aria-label={tr("Perfil")}
            onClick={() => {
              show("profile");
            }}
          >
            <b>{actors[role].split(" ").map((v) => v[0])}</b>
            <span>
              {actors[role]}
              <small>{roles()[role]}</small>
            </span>
            <ChevronDown size={14} />
          </button>
        </header>
        <main id="main" key={path.join("/")}>
          <div className="between crumb">
            <div className="row">
              <Link to="/dashboard">CareOps AI</Link>
              <ChevronRight size={12} />
              {labels()[index]}
              {path[2] && " / " + path[2]}
            </div>
            <Banner />
          </div>
          {index !== 0 && (
            <div className="between pageTitle">
              <h1>{labels()[index]}</h1>
              <Role />
            </div>
          )}
          <Suspense fallback={<div className="skeleton" />}>
            <Outlet />
          </Suspense>
        </main>
      </div>
      {pop === "nav" && (
        <Modal title="CareOps AI" close={close} drawer>
          {nav}
        </Modal>
      )}
      {pop === "center" && (
        <Modal title={center()} close={close}>
          <p>{tr("Sede principal · Bogotá · Centro ficticio")}</p>
          <Link onClick={close} to="/services">
            {labels()[3]}
          </Link>
        </Modal>
      )}
      {pop === "profile" && (
        <Modal title={actors[role]} close={close}>
          <Role />
          <p>{tr("El rol solo modifica la demostración. No autentica usuarios.")}</p>
          <Link to="/settings" onClick={close}>
            {labels()[12]}
          </Link>
          <Link
            to="/login"
            onClick={() => {
              localStorage.removeItem("remember");
            }}
            className="row"
          >
            <LogOut />
            {tr("Salir")}
          </Link>
        </Modal>
      )}
      {(pop === "search" || pop === "bell") && (
        <Modal
          title={pop === "search" ? tr("Buscar") : tr("Notificaciones")}
          close={close}
          drawer={pop === "bell"}
        >
          {pop === "search" && (
            <>
              <input
                aria-label={tr("Buscar")}
                value={q}
                onChange={(e) => {
                  search(e.target.value);
                }}
                placeholder={tr("Pantallas e incidentes…")}
              />
              {paths.map(
                (p, j) =>
                  match(labels()[j]) && (
                    <Link key={p} onClick={close} to={"/" + p}>
                      {labels()[j]}
                    </Link>
                  ),
              )}
            </>
          )}
          {(pop === "bell" ? open : rows)
            .filter((i) => match(i.id + title(i)))
            .slice(0, 8)
            .map((i) => (
              <Link onClick={close} key={i.id} to={"/incidents/" + i.id}>
                {i.id} · {title(i)}
              </Link>
            ))}
        </Modal>
      )}
    </div>
  );
}
