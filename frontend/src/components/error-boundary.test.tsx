import { fireEvent, render, screen } from "@testing-library/react";
import type { ReactNode } from "react";
import { describe, expect, it, vi } from "vitest";

import { ErrorBoundary } from "@/components/error-boundary";
import i18n from "@/lib/i18n";

function ThrowingComponent(): ReactNode {
  throw new Error("synthetic render failure");
}

describe("ErrorBoundary", () => {
  it("renders the children when nothing fails", () => {
    render(
      <ErrorBoundary>
        <p>All good</p>
      </ErrorBoundary>,
    );

    expect(screen.getByText("All good")).toBeInTheDocument();
  });

  it("renders a safe fallback and reloads on demand", () => {
    const consoleError = vi.spyOn(console, "error").mockImplementation(() => undefined);
    const reload = vi.fn();
    const originalLocation = window.location;

    Object.defineProperty(window, "location", {
      configurable: true,
      value: { reload },
    });

    render(
      <ErrorBoundary>
        <ThrowingComponent />
      </ErrorBoundary>,
    );

    expect(screen.getByText(i18n.t("errors.boundaryTitle"))).toBeInTheDocument();
    expect(screen.getByText(i18n.t("errors.boundaryDescription"))).toBeInTheDocument();
    expect(consoleError).toHaveBeenCalled();

    fireEvent.click(screen.getByRole("button", { name: i18n.t("errors.reload") }));
    expect(reload).toHaveBeenCalledTimes(1);

    Object.defineProperty(window, "location", {
      configurable: true,
      value: originalLocation,
    });
    consoleError.mockRestore();
  });
});
