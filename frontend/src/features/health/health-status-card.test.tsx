import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { HealthStatusCard } from "@/features/health/health-status-card";
import { getHealth, HealthCheckError } from "@/services/health";

import i18n from "@/lib/i18n";

vi.mock("@/services/health", async (importOriginal) => {
  const actual = await importOriginal<typeof import("@/services/health")>();
  return { ...actual, getHealth: vi.fn() };
});

const getHealthMock = vi.mocked(getHealth);

const HEALTH = {
  status: "ok",
  service: "CareOps AI",
  version: "0.1.0",
  environment: "development",
} as const;

describe("HealthStatusCard", () => {
  beforeEach(async () => {
    await i18n.changeLanguage("en");
    getHealthMock.mockReset();
  });

  it("shows the backend details when the API is reachable", async () => {
    getHealthMock.mockResolvedValue(HEALTH);

    render(<HealthStatusCard />);

    expect(await screen.findByText("CareOps AI")).toBeInTheDocument();
    expect(screen.getByText("0.1.0")).toBeInTheDocument();
    expect(screen.getByText("development")).toBeInTheDocument();
    expect(screen.getByText("GET http://localhost:8000/api/v1/health")).toBeInTheDocument();
    expect(screen.getAllByText("Backend online").length).toBeGreaterThan(0);
  });

  it("shows a failure message when the API is unreachable", async () => {
    getHealthMock.mockRejectedValue(new HealthCheckError("network"));

    render(<HealthStatusCard />);

    expect(await screen.findByRole("alert")).toHaveTextContent(
      "Could not connect to the server. Check that the backend/AWS is available and try again.",
    );
    expect(screen.getAllByText("Not connected to server").length).toBeGreaterThan(0);
  });

  it("requests the API again when the user retries", async () => {
    const user = userEvent.setup();
    getHealthMock.mockResolvedValue(HEALTH);

    render(<HealthStatusCard />);

    await screen.findByText("CareOps AI");
    await user.click(screen.getByRole("button", { name: /retry/i }));

    await waitFor(() => {
      expect(getHealthMock).toHaveBeenCalledTimes(2);
    });
    expect(screen.getByText("CareOps AI")).toBeInTheDocument();
  });
});
