(() => {
  const byId = (id) => document.getElementById(id);
  const add = (parent, tag, text, cls = "") => {
    const el = document.createElement(tag);
    el.textContent = text;
    el.className = cls;
    parent.append(el);
    return el;
  };
  let mode = "all";
  const names = { critical: "Crítico", high: "Alto", medium: "Medio", low: "Bajo" };
  async function read(path) {
    const route = "/api/v1/" + path;
    const start = performance.now();
    const response = await fetch(route, { cache: "no-store", signal: AbortSignal.timeout(10000) });
    const data = await response.json();
    const log = byId("log");
    const entry = document.createElement("div");
    entry.className = "log";
    add(entry, "code", "GET " + route);
    add(
      entry,
      "small",
      new Date().toLocaleTimeString("es-CO", { hour12: false }) +
        "   ·   HTTP " +
        response.status +
        "   ·   " +
        Math.round(performance.now() - start) +
        " ms" +
        (data.items ? "   ·   " + data.items.length + " registros" : ""),
    );
    log.prepend(entry);
    if (log.children.length > 5) log.lastChild.remove();
    if (!response.ok) throw Error("HTTP " + response.status);
    return data;
  }
  async function load(next) {
    mode = next;
    const list = byId("list"),
      detail = byId("detail"),
      state = byId("status");
    list.replaceChildren();
    detail.hidden = true;
    state.textContent = "Consultando…";
    document.querySelectorAll("button").forEach((b) => {
      b.disabled = true;
      if (b.id !== "refresh") b.setAttribute("aria-pressed", String(b.id === mode));
    });
    try {
      const health = await read("health");
      if (health.status !== "ok") throw Error("Servicio no disponible");
      const services = (
        await read("catalog/services" + (mode === "critical" ? "?tier=critical" : ""))
      ).items;
      const flows = (await read("catalog/workflows")).items;
      const rows = mode === "flows" ? flows : services;
      byId("all").textContent =
        mode === "critical" ? "Servicios" : "Servicios · " + services.length;
      byId("flows").textContent = "Procesos · " + flows.length;
      state.textContent = rows.length + " resultados · API v" + health.version;
      for (const item of rows) {
        const row = add(list, "div", "", "line");
        add(row, "b", item.name);
        if (mode === "flows") {
          add(row, "button", "Ver dependencias").onclick = () => {
            detail.replaceChildren();
            add(detail, "b", item.name + " · " + item.service_ids.length + " servicios requeridos");
            for (const id of item.service_ids)
              add(detail, "div", "→  " + (services.find((s) => s.id === id)?.name ?? id));
            detail.hidden = false;
          };
        } else {
          add(row, "span", names[item.tier] ?? item.tier);
          add(row, "em", item.status === "operational" ? "Operativo" : item.status);
        }
      }
    } catch (e) {
      state.textContent = "No conectado al servidor · " + e.message;
    } finally {
      document.querySelectorAll("button").forEach((b) => (b.disabled = false));
    }
  }
  for (const id of ["all", "critical", "flows"]) byId(id).onclick = () => load(id);
  byId("refresh").onclick = () => load(mode);
  load(mode);
})();
