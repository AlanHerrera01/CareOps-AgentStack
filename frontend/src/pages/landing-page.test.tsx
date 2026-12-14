import { fireEvent, render, screen } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";

import i18n from "@/lib/i18n";
import { LandingPage } from "@/pages/landing-page";
import { HttpError } from "@/services/http";

const healthMock = vi.hoisted(() => ({ useHealth: vi.fn() }));

vi.mock("@/hooks/use-health", () => ({
  useHealth: healthMock.useHealth,
}));

describe("LandingPage", () => {
  beforeEach(async () => {
    await i18n.changeLanguage("en");
    healthMock.useHealth.mockReset();
  });

  it("renders the value proposition while the health check is pending", () => {
    healthMock.useHealth.mockReturnValue({ isPending: true, isError: false });

    render(<LandingPage />);

    expect(
      screen.getByRole("heading", {
        level: 1,
        name: "Restore critical services with evidence, validation and human control.",
      }),
    ).toBeInTheDocument();
    expect(screen.getByText("Checking the API...")).toBeInTheDocument();
  });

  it("renders connected service details on success", () => {
    healthMock.useHealth.mockReturnValue({
      isPending: false,
      isError: false,
      data: { status: "healthy", service: "careops-api", version: "0.1.0" },
    });

    render(<LandingPage />);

    expect(screen.getByText("Backend online")).toBeInTheDocument();
    expect(screen.getByText("careops-api")).toBeInTheDocument();
  });

  it("shows an error state and retries on demand", () => {
    const refetch = vi.fn();
    healthMock.useHealth.mockReturnValue({
      isPending: false,
      isError: true,
      error: new HttpError("network"),
      refetch,
    });

    render(<LandingPage />);

    expect(screen.getByText("Backend unavailable")).toBeInTheDocument();
    expect(
      screen.getByText("Could not reach the backend. Start the API and try again."),
    ).toBeInTheDocument();

    fireEvent.click(screen.getByRole("button", { name: "Retry" }));
    expect(refetch).toHaveBeenCalledTimes(1);
  });

  it("renders the architecture and capability sections", () => {
    healthMock.useHealth.mockReturnValue({ isPending: true, isError: false });

    render(<LandingPage />);

    expect(
      screen.getByRole("heading", { name: "Architecture built to earn trust" }),
    ).toBeInTheDocument();
    expect(screen.getByText("Six specialist agents")).toBeInTheDocument();
    expect(screen.getByText("Human approval gate")).toBeInTheDocument();
  });

  it("switches the interface language", async () => {
    healthMock.useHealth.mockReturnValue({ isPending: true, isError: false });

    render(<LandingPage />);
    await i18n.changeLanguage("es");

    expect(
      await screen.findByRole("heading", {
        level: 1,
        name: "Recupera servicios críticos con evidencia, validación y control humano.",
      }),
    ).toBeInTheDocument();
  });
});
