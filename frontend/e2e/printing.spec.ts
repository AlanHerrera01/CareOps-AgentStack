import { test, expect } from "@playwright/test";
test("mobile printing, validation failure and rejection", async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto("/dashboard");
  await page.getByRole("button", { name: "Menú" }).click();
  await page.getByRole("link", { name: "Centro de pruebas" }).click();
  await page.getByRole("button", { name: "Inyectar incidente" }).last().click();
  await page.getByText("Abrir incidente", { exact: false }).click();
  for (const name of [
    "Iniciar investigación",
    "Proponer solución",
    "Validar solución",
    "Probar escenario de fallo",
    "Reintentar",
    "Proponer solución",
    "Validar solución",
    "Completar pruebas",
    "Solicitar aprobación",
    "Rechazar",
  ]) {
    await page.getByRole("button", { name, exact: true }).click();
  }
  const dialog = page.getByRole("dialog");
  const reject = dialog.getByRole("button", { name: "Rechazar" });
  await expect(reject).toBeDisabled();
  await dialog.getByRole("textbox").fill("Revisar evidencia");
  await reject.click();
  await expect(page.getByText("Revisar evidencia", { exact: false })).toBeVisible();
  await page.getByRole("combobox", { name: "Perfil de prueba" }).selectOption("3");
  await expect(page.getByRole("button", { name: "Revisar plan" })).toHaveCount(0);
});
test("registration and search", async ({ page }) => {
  await page.goto("/incidents");
  await page.getByRole("button", { name: "Registrar incidente" }).click();
  await page.getByLabel("Nombre ficticio").fill("Demo ABC");
  await page.getByRole("button", { name: "Guardar" }).click();
  await page.getByPlaceholder("Buscar incidente…").fill("Demo ABC");
  await expect(page.locator("tbody tr")).toHaveCount(1);
  await page.keyboard.press("Control+k");
  await page.getByRole("dialog").getByRole("textbox").fill("Demo ABC");
  await page.getByRole("dialog").getByRole("link").click();
  await expect(page.locator("h2").first()).toHaveText("Demo ABC");
});
test("API failure remains visible and retry loads validated data", async ({ page }) => {
  let failed = true;
  await page.route("**/api/v1/**", async (route) => {
    const url = route.request().url();
    const service = {
      id: "6f1c2e4a-0f5d-4d1e-9b7a-2f0f3f9c1a11",
      status: "ok",
      tier: "critical",
      synthetic: true,
      name: "API Example",
    };
    await route.fulfill({
      json: url.endsWith("health")
        ? { status: "ok", service: "CareOps", version: "1", environment: "test" }
        : failed
          ? {}
          : { items: url.endsWith("services") ? [service] : [] },
    });
  });
  await page.goto("/api-status");
  await expect(page.getByText("No se pudo consultar la API")).toBeVisible();
  failed = false;
  await page.getByRole("alert").getByRole("button").click();
  await expect(page.getByText("API Example", { exact: false })).toBeVisible();
});
