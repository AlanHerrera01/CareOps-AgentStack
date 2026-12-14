import { tr } from "@/lib/text";
import { stage, type Incident } from "@/services/demo/model";
export const agentNames = [
  "Orchestrator",
  "Diagnostic",
  "Human Impact",
  "Recovery",
  "Validation",
  "Verification",
];
export const agentTasks = () => [
  tr("Coordinar investigación"),
  tr("Analizar telemetría"),
  tr("Estimar impacto"),
  tr("Preparar plan"),
  tr("Probar en aislamiento"),
  tr("Verificar recuperación"),
];
export function agentState(rows: Incident[], j: number) {
  const start = [1, 2, 2, 3, 4, 8][j],
    finish = [9, 3, 3, 4, 5, 9][j];
  const ss = rows.map(stage);
  if (ss.includes(14) && j === 4) return { name: tr("Fallo"), tone: "red" };
  if (ss.includes(15) && !j) return { name: tr("Escalado"), tone: "orange" };
  if (ss.some((k) => k >= start && k < finish)) return { name: tr("En ejecución"), tone: "purple" };
  if (ss.some((k) => k >= finish && k <= 12)) return { name: tr("Completado"), tone: "green" };
  return rows.length
    ? { name: tr("En espera"), tone: "orange" }
    : { name: tr("Inactivo"), tone: "blue" };
}
