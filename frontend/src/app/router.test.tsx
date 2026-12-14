import { render, screen } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { App } from "@/app/app";
import i18n from "@/lib/i18n";
import { incidentDetailFixture, incidentListFixture, serviceListFixture } from "@/test/fixtures";

const dataMocks = vi.hoisted(() => ({
  useHealth: vi.fn(),
  useServices: vi.fn(),
  useIncidents: vi.fn(),
  useIncident: vi.fn(),
}));

vi.mock("@/hooks/use-health", () => ({ useHealth: dataMocks.useHealth }));
vi.mock("@/hooks/use-services", () => ({ useServices: dataMocks.useServices }));
vi.mock("@/hooks/use-incidents", () => ({ useIncidents: dataMocks.useIncidents }));
vi.mock("@/hooks/use-incident", () => ({ useIncident: dataMocks.useIncident }));

function resolved<T>(data: T) {
  return {
    isPending: false,
    isError: false,
    data,
    refetch: vi.fn(),
  };
}

describe("app routing", () => {
  beforeEach(async () => {
    await i18n.changeLanguage("en");
    dataMocks.useHealth.mockReturnValue(
      resolved({ status: "healthy", service: "careops-api", version: "0.1.0" }),
    );
    dataMocks.useServices.mockReturnValue(resolved(serviceListFixture));
    dataMocks.useIncidents.mockReturnValue(resolved(incidentListFixture));
    dataMocks.useIncident.mockReturnValue(resolved(incidentDetailFixture));
  });

  it("renders the service catalog route", () => {
    window.history.pushState({}, "", "/services");

    render(<App />);

    expect(screen.getByRole("heading", { level: 1, name: "Service catalog" })).toBeInTheDocument();
    expect(screen.getByRole("link", { name: "Services" })).toHaveAttribute("href", "/services");
  });

  it("renders the incidents route", () => {
    window.history.pushState({}, "", "/incidents");

    render(<App />);

    expect(
      screen.getByRole("heading", { level: 1, name: "Incident workspace" }),
    ).toBeInTheDocument();
    expect(screen.getByRole("link", { name: "Incidents" })).toHaveAttribute("href", "/incidents");
  });

  it("renders the incident detail route", () => {
    window.history.pushState({}, "", "/incidents/inc-2026-0001");

    render(<App />);

    expect(
      screen.getByRole("heading", { level: 1, name: incidentDetailFixture.title }),
    ).toBeInTheDocument();
    expect(dataMocks.useIncident).toHaveBeenCalledWith("inc-2026-0001");
  });
});
