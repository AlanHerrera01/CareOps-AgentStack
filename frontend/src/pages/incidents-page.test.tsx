import { fireEvent, render, screen } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";
import { MemoryRouter } from "react-router-dom";

import i18n from "@/lib/i18n";
import { IncidentsPage } from "@/pages/incidents-page";
import { HttpError } from "@/services/http";
import {
  incidentListFixture,
  incidentSummaryFixture,
  secondIncidentSummaryFixture,
} from "@/test/fixtures";
import type { IncidentFilters } from "@/types/incidents";

const incidentsMock = vi.hoisted(() => ({ useIncidents: vi.fn() }));

vi.mock("@/hooks/use-incidents", () => ({
  useIncidents: incidentsMock.useIncidents,
}));

function renderPage() {
  return render(
    <MemoryRouter>
      <IncidentsPage />
    </MemoryRouter>,
  );
}

describe("IncidentsPage", () => {
  beforeEach(async () => {
    await i18n.changeLanguage("en");
    incidentsMock.useIncidents.mockReset();
  });

  it("shows a loading state", () => {
    incidentsMock.useIncidents.mockReturnValue({
      isPending: true,
      isError: false,
      data: undefined,
      refetch: vi.fn(),
    });

    renderPage();

    expect(screen.getByText("Loading incidents...")).toBeInTheDocument();
  });

  it("shows an error state and retries", () => {
    const refetch = vi.fn();
    incidentsMock.useIncidents.mockReturnValue({
      isPending: false,
      isError: true,
      error: new HttpError("network"),
      data: undefined,
      refetch,
    });

    renderPage();

    expect(screen.getByText("The incidents could not be loaded.")).toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: "Retry" }));
    expect(refetch).toHaveBeenCalledOnce();
  });

  it("renders incidents with severity, status and links", () => {
    incidentsMock.useIncidents.mockReturnValue({
      isPending: false,
      isError: false,
      data: incidentListFixture,
      refetch: vi.fn(),
    });

    renderPage();

    expect(
      screen.getByRole("heading", { level: 1, name: "Incident workspace" }),
    ).toBeInTheDocument();
    expect(screen.getByText("2 incidents")).toBeInTheDocument();
    expect(
      screen.getByText("Medication order queue growth after gateway certificate rotation"),
    ).toBeInTheDocument();
    expect(screen.getAllByText("Critical").length).toBeGreaterThan(0);
    expect(screen.getAllByText("Investigating").length).toBeGreaterThan(0);
    expect(screen.getAllByText("Mitigated").length).toBeGreaterThan(0);
    expect(screen.getByText("2 services")).toBeInTheDocument();
    expect(screen.getByText("2 evidence items")).toBeInTheDocument();
    expect(screen.getByRole("link", { name: /Medication order queue growth/ })).toHaveAttribute(
      "href",
      "/incidents/inc-2026-0001",
    );
  });

  it("shows an empty state when filters match nothing", () => {
    incidentsMock.useIncidents.mockReturnValue({
      isPending: false,
      isError: false,
      data: { items: [], total: 0, limit: 6, offset: 0 },
      refetch: vi.fn(),
    });

    renderPage();

    expect(screen.getByText("No incidents match the current filters.")).toBeInTheDocument();
  });

  it("applies severity, status and search filters and clears them", () => {
    incidentsMock.useIncidents.mockReturnValue({
      isPending: false,
      isError: false,
      data: incidentListFixture,
      refetch: vi.fn(),
    });

    renderPage();

    expect(incidentsMock.useIncidents).toHaveBeenLastCalledWith({ limit: 6, offset: 0 });

    fireEvent.change(screen.getByLabelText("Severity"), { target: { value: "critical" } });
    expect(incidentsMock.useIncidents).toHaveBeenLastCalledWith({
      severity: "critical",
      limit: 6,
      offset: 0,
    });

    fireEvent.change(screen.getByLabelText("Status"), { target: { value: "resolved" } });
    expect(incidentsMock.useIncidents).toHaveBeenLastCalledWith({
      severity: "critical",
      status: "resolved",
      limit: 6,
      offset: 0,
    });

    fireEvent.change(screen.getByLabelText("Search"), { target: { value: " gateway " } });
    fireEvent.click(screen.getByRole("button", { name: "Apply" }));
    expect(incidentsMock.useIncidents).toHaveBeenLastCalledWith({
      severity: "critical",
      status: "resolved",
      search: "gateway",
      limit: 6,
      offset: 0,
    });

    fireEvent.click(screen.getByRole("button", { name: "Clear" }));
    expect(incidentsMock.useIncidents).toHaveBeenLastCalledWith({ limit: 6, offset: 0 });
  });

  it("paginates through the result set", () => {
    incidentsMock.useIncidents.mockImplementation((filters: IncidentFilters) => ({
      isPending: false,
      isError: false,
      refetch: vi.fn(),
      data: {
        items: filters.offset === 0 ? [incidentSummaryFixture] : [secondIncidentSummaryFixture],
        total: 8,
        limit: 6,
        offset: filters.offset,
      },
    }));

    renderPage();

    const previous = screen.getByRole("button", { name: "Previous" });
    expect(previous).toBeDisabled();
    expect(screen.getByText("Showing 1–1 of 8")).toBeInTheDocument();

    fireEvent.click(screen.getByRole("button", { name: "Next" }));
    expect(incidentsMock.useIncidents).toHaveBeenLastCalledWith({ limit: 6, offset: 6 });
    expect(previous).toBeEnabled();

    fireEvent.click(previous);
    expect(incidentsMock.useIncidents).toHaveBeenLastCalledWith({ limit: 6, offset: 0 });
  });
});
