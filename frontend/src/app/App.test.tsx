import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { expect, it } from "vitest";
import { App } from "./App";
import i18n from "@/lib/i18n";
it("switches the demo sign-in language and stores only the preference", async () => {
  await i18n.changeLanguage("es");
  window.history.pushState({}, "", "/login");
  render(<App />);
  const user = userEvent.setup();
  await user.click(await screen.findByRole("button", { name: "Cambiar idioma" }));
  expect(await screen.findByRole("link", { name: "Enter demo" })).toHaveAttribute(
    "href",
    "/dashboard",
  );
  expect(localStorage.getItem("careops.language")).toBe("en");
  expect(document.documentElement.lang).toBe("en");
});
