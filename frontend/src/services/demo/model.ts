import { tr } from "@/lib/text";
export const roles = () => [
  tr("Administrador"),
  tr("Técnico TI"),
  tr("Coordinador operativo"),
  tr("Auditor"),
];
export const actors = ["Valentina Ruiz", "Andrés Torres", "Laura Gómez", "Diego Cruz"];
export const severity = () => [tr("Crítica"), tr("Alta"), tr("Media"), tr("Baja")];
export const states = () => [
  tr("Detectado"),
  tr("Clasificado"),
  tr("En investigación"),
  tr("Solución propuesta"),
  tr("En validación"),
  tr("Validado"),
  tr("Esperando aprobación"),
  tr("Aprobado"),
  tr("En ejecución"),
  tr("Recuperado técnicamente"),
  tr("Recuperado operativamente"),
  tr("Resuelto"),
  tr("Cerrado"),
  tr("Rechazado"),
  tr("Fallo"),
  tr("Escalado"),
  tr("Cambios solicitados"),
];
export const actions = () => [
  tr("Clasificar"),
  tr("Iniciar investigación"),
  tr("Proponer solución"),
  tr("Validar solución"),
  tr("Completar pruebas"),
  tr("Solicitar aprobación"),
  tr("Aprobar"),
  tr("Ejecutar recuperación de prueba"),
  tr("Verificar técnicamente"),
  tr("Confirmar recuperación operativa"),
  tr("Resolver"),
  tr("Cerrar incidente"),
  "",
  tr("Revisar plan"),
  tr("Reintentar"),
  tr("Reabrir investigación"),
  tr("Revisar plan"),
];
export const center = () => tr("Centro Médico San Gabriel");
export const catalog = () => [
  [
    tr("Agendamiento de citas"),
    tr("Fallo del sistema de citas"),
    tr("Error de conexión con base de datos"),
    tr("Restaurar el pool de conexiones"),
    tr("Asignación de citas"),
    tr("Escalar a coordinación"),
  ],
  [
    tr("Impresión administrativa"),
    tr("Fallo de impresión administrativa"),
    tr("Cola de impresión bloqueada"),
    tr("Reiniciar la cola de impresión"),
    tr("Entrega de documentos"),
    tr("Usar la impresora de recepción"),
  ],
  [
    tr("Autenticación"),
    tr("Interrupción de autenticación"),
    tr("Sesiones agotadas"),
    tr("Renovar el servicio de sesiones"),
    tr("Acceso al portal"),
    tr("Escalar a soporte"),
  ],
  [
    tr("Sistema de recepción"),
    tr("Latencia en recepción"),
    tr("Caché saturada"),
    tr("Rotar la caché"),
    tr("Registro de llegadas"),
    tr("Activar registro manual"),
  ],
  [
    tr("Infraestructura de red"),
    tr("Pérdida de conectividad"),
    tr("Enlace inestable"),
    tr("Conmutar al enlace secundario"),
    tr("Conectividad interna"),
    tr("Usar red secundaria"),
  ],
  [
    tr("Base de datos de citas"),
    tr("Timeout en base de datos"),
    tr("Límite de conexiones"),
    tr("Restablecer conexiones"),
    tr("Consulta de agenda"),
    tr("Escalar a soporte"),
  ],
  [
    tr("Portal de resultados"),
    tr("Portal de resultados no disponible"),
    tr("API sin respuesta"),
    tr("Reiniciar la réplica API"),
    tr("Consulta de resultados"),
    tr("Escalar a coordinación"),
  ],
  [
    tr("Mensajería"),
    tr("Demora en notificaciones"),
    tr("Cola saturada"),
    tr("Rotar el consumidor"),
    tr("Avisos administrativos"),
    tr("Usar extensión interna"),
  ],
  ...[
    "API Gateway",
    "DNS",
    "VPN",
    "Wi-Fi",
    "ERP",
    "PACS",
    "HL7",
    "FHIR",
    "LDAP",
    "SMTP",
    "Backups",
    "Proxy",
    "ETL",
    "NTP",
    "Storage",
    "VoIP",
  ].map((n) => [
    n,
    tr("Degradación") + " · " + n,
    tr("Latencia elevada"),
    tr("Restaurar réplica"),
    n,
    tr("Usar réplica"),
  ]),
];
export const dependencies = [
  [8],
  [4],
  [16],
  [2],
  [9],
  [],
  [8],
  [17],
  [5],
  [],
  [4],
  [4],
  [2],
  [22],
  [8],
  [8],
  [],
  [9],
  [22],
  [4],
  [5],
  [],
  [],
  [4],
];
export const profiles = [
  [25, 3, 1, 0],
  [2, 0, 3, 1],
  [18, 4, 1, 0],
  [7, 1, 2, 1],
  [12, 2, 1, 1],
  [23, 3, 1, 0],
  [32, 6, 0, 0],
  [3, 0, 3, 1],
];
export function profile(s: number) {
  return profiles[s] ?? [4, 0, 2, 1];
}
export interface EventEntry {
  at: number;
  step: number;
  role: number;
  note: string;
  expires?: number;
}
export interface Incident {
  id: string;
  s: number;
  title?: string;
  events: EventEntry[];
}
export const last = (i: Incident) => i.events[i.events.length - 1];
export const expiry = (e: EventEntry) => e.expires ?? e.at + 3600000;
export const stage = (i: Incident) => last(i).step;
export const active = (i: Incident) => ![10, 11, 12].includes(stage(i));
export const title = (i: Incident) => i.title ?? catalog()[i.s][1];
export const minutes = (i: Incident, now: number) =>
  Math.max(
    0,
    Math.round(((i.events.find((e) => e.step === 10)?.at ?? now) - i.events[0].at) / 60000),
  );
export function create(
  id: number,
  s: number,
  at: number,
  end = 1,
  duration = 1,
  title?: string,
  creator = 1,
): Incident {
  return {
    id: "INC-" + String(id),
    s,
    title,
    events: Array.from({ length: end + 1 }, (_, step) => ({
      step,
      at: at + Math.floor((duration * 60000 * step) / Math.max(end, 1)),
      role: step >= 10 ? 2 : step <= 1 ? creator : 1,
      note: "",
    })),
  };
}
export function seed(now: number) {
  const rows = [
    create(1048, 6, now - 720000, 2, 7),
    create(1047, 2, now - 1680000, 6, 24),
    create(1046, 3, now - 3060000, 3, 39),
    create(1045, 7, now - 4920000, 1),
  ];
  let id = 1044;
  [
    1, 2, 1, 3, 4, 2, 1, 2, 5, 3, 1, 2, 4, 3, 2, 5, 6, 3, 2, 4, 3, 2, 1, 2, 3, 1, 2, 4, 3, 2, 4, 1,
    2, 3, 4, 1, 2, 1, 2, 3, 1, 1, 2, 3, 2, 1, 3, 2,
  ].forEach((count, h) => {
    for (let n = 0; n < count; n++)
      rows.push(
        create(id--, (id * 3) % 8, now - (h * 30 + 100 + n * 4) * 60000, 12, 12 + (id % 36)),
      );
  });
  return rows;
}
export function possible(i: Incident, role: number, now: number) {
  const k = stage(i);
  if (role === 3 || k === 12) return [];
  if (
    k >= 10 &&
    k <= 11 &&
    (!i.events.some((e) => e.step === 9) || !i.events.some((e) => e.step === 10 && e.role === 2))
  )
    return [];
  if (k === 9) return role === 2 ? [10] : [];
  if ((role === 2 && k < 10) || (role === 2 && k > 12)) return [];
  if (k === 6)
    return [
      ...(role === 1 && i.events.at(-2)?.step === 5 && now < expiry(last(i)) ? [7] : []),
      13,
      16,
    ];
  if (k > 12) return [2];
  return [k + 1, ...(k === 4 ? [14] : []), ...(k < 5 ? [15] : [])];
}
export function advance(i: Incident, role: number, step: number, now: number, note = "", ttl = 60) {
  if (!possible(i, role, now).includes(step) || ([13, 16].includes(step) && !note.trim())) return i;
  return {
    ...i,
    events: [
      ...i.events,
      { at: now, step, role, note, expires: step === 6 ? now + ttl * 60000 : undefined },
    ],
  };
}
