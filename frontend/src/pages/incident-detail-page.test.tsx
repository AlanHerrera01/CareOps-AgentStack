import { fireEvent, render, screen } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";
import { MemoryRouter, Route, Routes } from "react-router-dom";

import i18n from "@/lib/i18n";
import { IncidentDetailPage } from "@/pages/incident-detail-page";
import { HttpError } from "@/services/http";
import { incidentDetailFixture } from "@/test/fixtures";

const incidentMock = vi.hoisted(() => ({ useIncident: vi.fn() }));

vi.mock("@/hooks/use-incident", () => ({
  useIncident: incidentMock.useIncident,
}));

function renderDetail() {
  return render(
    <MemoryRouter initialEntries={["/incidents/inc-2026-0001"]}>
      <Routes>
        <Route path="/incidents/:incidentId" element={<IncidentDetailPage />} />
      </Routes>
    </MemoryRouter>,
  );
}

describe("IncidentDetailPage", () => {
  beforeEach(async () => {
    await i18n.changeLanguage("en");
    incidentMock.useIncident.mockReset();
  });

  it("shows a loading state", () => {
    incidentMock.useIncident.mockReturnValue({
      isPending: true,
      isError: false,
      data: undefined,
      refetch: vi.fn(),
    });

    renderDetail();

    expect(screen.getByText("Loading incident...")).toBeInTheDocument();
    expect(screen.getByRole("link", { name: "Back to incidents" })).toHaveAttribute(
      "href",
      "/incidents",
    );
  });

  it("shows a dedicated not-found state for a 404", () => {
    incidentMock.useIncident.mockReturnValue({
      isPending: false,
      isError: true,
      error: new HttpError("unexpected_status", 404),
      data: undefined,
      refetch: vi.fn(),
    });

    renderDetail();

    expect(
      screen.getByRole("heading", { level: 1, name: "Incident not found" }),
    ).toBeInTheDocument();
    expect(
      screen.getByText("The requested incident does not exist in the synthetic dataset."),
    ).toBeInTheDocument();
    expect(screen.getAllByRole("link", { name: "Back to incidents" })).toHaveLength(2);
  });

  it("shows an error state and retries", () => {
    const refetch = vi.fn();
    incidentMock.useIncident.mockReturnValue({
      isPending: false,
      isError: true,
      error: new HttpError("network"),
      data: undefined,
      refetch,
    });

    renderDetail();

    expect(screen.getByText("The incident could not be loaded.")).toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: "Retry" }));
    expect(refetch).toHaveBeenCalledOnce();
  });

  it("renders the incident, affected services and evidence timeline", () => {
    incidentMock.useIncident.mockReturnValue({
      isPending: false,
      isError: false,
      data: incidentDetailFixture,
      refetch: vi.fn(),
    });

    renderDetail();

    expect(
      screen.getByRole("heading", { level: 1, name: incidentDetailFixture.title }),
    ).toBeInTheDocument();
    expect(screen.getByText("INC-2026-0001")).toBeInTheDocument();
    expect(screen.getByText("Integration On-Call")).toBeInTheDocument();
    expect(screen.getByText("Integration Gateway")).toBeInTheDocument();
    expect(screen.getByText(/Medication order queue growth/)).toBeInTheDocument();
    expect(screen.getAllByText("Evidence timeline")).toHaveLength(2);
    expect(
      screen.getByText("Certificate rotation applied to the integration gateway"),
    ).toBeInTheDocument();
    expect(screen.getByText("TLS handshake failures on the order connector")).toBeInTheDocument();
    expect(screen.getByText("95%")).toBeInTheDocument();
    expect(screen.getByText("80%")).toBeInTheDocument();

    const progressBars = screen.getAllByRole("progressbar", { name: "Confidence" });
    expect(progressBars).toHaveLength(2);
    expect(progressBars[0]).toHaveAttribute("aria-valuenow", "95");
  });

  it("renders the empty relations variant", () => {
    incidentMock.useIncident.mockReturnValue({
      isPending: false,
      isError: false,
      data: {
        ...incidentDetailFixture,
        affectedServices: [],
        evidence: [],
        evidenceCount: 0,
      },
      refetch: vi.fn(),
    });

    renderDetail();

    expect(screen.getByText("No affected services were recorded.")).toBeInTheDocument();
    expect(screen.getByText("No evidence was recorded for this incident.")).toBeInTheDocument();
  });
});
