import { test, expect } from "@playwright/test";
test("demo recovery", async ({ page }) => {
  test.setTimeout(90000);
  const button = (name: string) => page.getByRole("button", { name, exact: true }).first();
  const click = async (name: string) => button(name).click({ timeout: 6500 });
  await page.goto("/login");
  await click("Ingresar");
  await expect(page.getByText("Introduce un correo válido")).toBeVisible();
  await page.getByText("Entrar al entorno demo").click();
  await expect(page.locator("h1")).toHaveText("Panel de operaciones");
  await click("Filtros");
  await page.getByLabel("Severidad").selectOption("1");
  await expect(page.locator("tbody tr")).toHaveCount(1);
  await page.goto("/simulator");
  await click("Inyectar incidente");
  await click("Inyectar incidente");
  await page.getByText("Comparar impacto").click();
  await page.getByText("Fallo del sistema de citas", { exact: true }).click();
  const url = page.url();
  await click("Iniciar investigación");
  await click("Agentes IA");
  await expect(page.locator(".react-flow__node")).toHaveCount(6);
  await page.locator(".react-flow__node").getByText("Diagnostic", { exact: true }).click();
  await expect(page.getByRole("dialog")).toContainText("Error de conexión");
  const trace = page.getByRole("button", { name: "Consultar dependencias" });
  await page.route("**/catalog/workflows", (route) => route.abort(), { times: 1 });
  await trace.click();
  await expect(page.getByRole("dialog").getByRole("alert")).toBeVisible();
  await trace.click();
  await expect(page.getByRole("dialog")).toContainText("Synthetic Core Database");
  await expect(page.getByRole("dialog")).toContainText("4 GET");
  await page.keyboard.press("Escape");
  await click("Evidencias");
  await expect(page.locator("pre")).toContainText("EV-");
  await click("Proponer solución");
  await click("Plan de recuperación");
  await page.getByText("Abrir laboratorio").click();
  await click("Validar solución");
  await click("Completar pruebas");
  await click("Solicitar aprobación");
  await page.goto("/approvals");
  await click("Aprobar");
  const dialog = page.getByRole("dialog");
  await expect(dialog.getByRole("button", { name: "Aprobar" })).toBeDisabled();
  await dialog.getByRole("checkbox").check();
  await dialog.getByRole("button", { name: "Aprobar" }).click();
  await page.goto(url);
  for (const action of [
    "Ejecutar recuperación de prueba",
    "Verificar técnicamente",
    "Confirmar recuperación operativa",
  ]) {
    if (action.startsWith("Confirmar")) {
      await expect(button(action)).toHaveCount(0);
      await page.getByRole("combobox", { name: "Perfil de prueba" }).selectOption("2");
    }
    await click(action);
    if (!action.startsWith("Verificar")) {
      await dialog.getByRole("checkbox").check();
      await dialog.getByRole("button", { name: action }).click();
    }
  }
  await click("Resolver");
  await click("Cerrar incidente");
  await click("Auditoría");
  await expect(page.locator("tbody")).toContainText("Cerrado");
  await page.reload();
  await expect(page.locator("main").getByText("Cerrado").first()).toBeVisible();
  await page.goto("/dashboard");
  await expect(page.locator(".metric strong").nth(1)).toHaveText("5");
  await click("Cambiar idioma");
  await expect(page.locator("h1")).toHaveText("Operations dashboard");
  await click("Switch theme");
  await page.reload();
  await expect(page.locator("html")).toHaveClass(/dark/);
  await page.locator(".plot svg").first().waitFor();
  if (process.env.E2E_URL)
    await page.screenshot({ path: "../output/playwright/dark.png", fullPage: true });
  await expect(page.locator("h1")).toHaveText("Operations dashboard");
});
test("screens", async ({ page }) => {
  test.setTimeout(120000);
  const errors: string[] = [];
  page.on("pageerror", (e) => errors.push(e.message));
  page.on("console", (m) => {
    if (m.type() === "error") errors.push(m.text());
  });
  for (const path of [
    "dashboard",
    "simulator",
    "agents",
    "dependencies",
    "services",
    "incidents",
    "incidents/INC-1048",
    "recovery-lab",
    "approvals",
    "impact",
    "audit",
    "continuity",
    "settings",
    "reports",
    "login",
  ]) {
    await page.setViewportSize({ width: 1440, height: 960 });
    await page.goto("/" + path);
    await page.locator("h1").first().waitFor();
    await page.locator(".skeleton").waitFor({ state: "detached" });
    await page.waitForTimeout(350);
    for (const width of path === "dashboard" ? [1440, 1920, 1280, 1024, 768, 390] : [1440, 390]) {
      await page.setViewportSize({ width, height: 960 });
      await page.waitForTimeout(250);
      expect
        .soft(await page.locator("body").evaluate((el) => el.scrollWidth), path + String(width))
        .toBeLessThanOrEqual(width);
      if (process.env.E2E_URL)
        await page.screenshot({
          path: "../output/playwright/" + path.replace("/", "-") + String(width) + ".png",
        });
    }
  }
  expect(errors).toEqual([]);
});
