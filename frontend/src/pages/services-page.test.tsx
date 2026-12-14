import { fireEvent, render, screen } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";

import i18n from "@/lib/i18n";
import { ServicesPage } from "@/pages/services-page";
import { HttpError } from "@/services/http";
import { serviceListFixture } from "@/test/fixtures";

const servicesMock = vi.hoisted(() => ({ useServices: vi.fn() }));

vi.mock("@/hooks/use-services", () => ({
  useServices: servicesMock.useServices,
}));

describe("ServicesPage", () => {
  beforeEach(async () => {
    await i18n.changeLanguage("en");
    servicesMock.useServices.mockReset();
  });

  it("shows a loading state", () => {
    servicesMock.useServices.mockReturnValue({
      isPending: true,
      isError: false,
      data: undefined,
      refetch: vi.fn(),
    });

    render(<ServicesPage />);

    expect(screen.getByText("Loading the service catalog...")).toBeInTheDocument();
  });

  it("shows an error state and retries", () => {
    const refetch = vi.fn();
    servicesMock.useServices.mockReturnValue({
      isPending: false,
      isError: true,
      error: new HttpError("network"),
      data: undefined,
      refetch,
    });

    render(<ServicesPage />);

    expect(screen.getByText("The service catalog could not be loaded.")).toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: "Retry" }));
    expect(refetch).toHaveBeenCalledOnce();
  });

  it("renders the service catalog with tiers and dependencies", () => {
    servicesMock.useServices.mockReturnValue({
      isPending: false,
      isError: false,
      data: serviceListFixture,
      refetch: vi.fn(),
    });

    render(<ServicesPage />);

    expect(screen.getByRole("heading", { level: 1, name: "Service catalog" })).toBeInTheDocument();
    expect(screen.getByText("2 services")).toBeInTheDocument();
    expect(screen.getByText("Core EHR Platform")).toBeInTheDocument();
    expect(screen.getByText("Integration Gateway")).toBeInTheDocument();
    expect(screen.getByText("No dependencies")).toBeInTheDocument();
    expect(screen.getAllByText("svc-ehr-core")).toHaveLength(2);
    expect(screen.getAllByText("Tier 1")).toHaveLength(2);
    expect(screen.getAllByText("Critical")).toHaveLength(2);
  });

  it("shows an empty state", () => {
    servicesMock.useServices.mockReturnValue({
      isPending: false,
      isError: false,
      data: { items: [], total: 0 },
      refetch: vi.fn(),
    });

    render(<ServicesPage />);

    expect(screen.getByText("The service catalog is empty.")).toBeInTheDocument();
  });
});
