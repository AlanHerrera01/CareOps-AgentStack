import { expect, test } from "@playwright/test";
test("shows backend health and security headers", async ({ page, request }) => {
  test.skip(
    Boolean(process.env.E2E_URL) && process.env.E2E_URL !== "http://localhost:8080",
    "Docker integration",
  );
  await page.addInitScript(() => {
    window.localStorage.setItem("careops.language", "en");
  });
  const response = await page.goto("/api-status");
  expect(response?.status()).toBe(200);
  const headers = response?.headers() ?? {};
  expect(headers["content-security-policy"]).toContain("default-src 'self'");
  expect(headers["x-content-type-options"]).toBe("nosniff");
  expect(headers["x-frame-options"]).toBe("DENY");
  await expect(page.getByText("Backend online").first()).toBeVisible();
  await expect(page.getByText("CareOps AI").first()).toBeVisible();
  await expect(page.getByText("0.1.0")).toBeVisible();
  await expect(page.getByText("production")).toBeVisible();
  await expect(page.getByRole("heading", { name: "Services", exact: true })).toBeVisible();
  await expect(page.getByRole("heading", { name: "Incidents", exact: true })).toBeVisible();
  const health = await request.get("/api/v1/health");
  expect(health.ok()).toBeTruthy();
  expect(await health.json()).toMatchObject({
    status: "ok",
    service: "CareOps AI",
    environment: "production",
  });
});
