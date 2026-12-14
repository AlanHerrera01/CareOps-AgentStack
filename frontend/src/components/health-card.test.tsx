import { fireEvent, render, screen } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { HealthCard } from "@/components/health-card";
import i18n from "@/lib/i18n";
import { HttpError } from "@/services/http";

const endpoint = "http://localhost:8000/api/v1/health";

describe("HealthCard", () => {
  beforeEach(async () => {
    await i18n.changeLanguage("en");
  });

  it("shows a loading state before the check resolves", () => {
    render(<HealthCard state={{ status: "loading" }} endpoint={endpoint} onRetry={vi.fn()} />);

    expect(screen.getByText("Checking the API...")).toBeInTheDocument();
  });

  it("shows the connected service details on success", () => {
    render(
      <HealthCard
        state={{
          status: "success",
          health: { status: "healthy", service: "careops-api", version: "0.1.0" },
        }}
        endpoint={endpoint}
        onRetry={vi.fn()}
      />,
    );

    expect(screen.getByText("Backend online")).toBeInTheDocument();
    expect(screen.getByText("careops-api")).toBeInTheDocument();
    expect(screen.getByText("0.1.0")).toBeInTheDocument();
    expect(screen.queryByRole("button", { name: "Retry" })).not.toBeInTheDocument();
  });

  it("explains an unexpected HTTP status and retries", () => {
    const onRetry = vi.fn();
    render(
      <HealthCard
        state={{
          status: "error",
          error: new HttpError("unexpected_status", 503),
          endpoint,
        }}
        endpoint={endpoint}
        onRetry={onRetry}
      />,
    );

    expect(screen.getByText("Backend unavailable")).toBeInTheDocument();
    expect(screen.getByText("The backend returned an unexpected HTTP status.")).toBeInTheDocument();

    fireEvent.click(screen.getByRole("button", { name: "Retry" }));
    expect(onRetry).toHaveBeenCalledTimes(1);
  });

  it("falls back to a network message for unknown errors", () => {
    render(
      <HealthCard
        state={{ status: "error", error: new Error("boom"), endpoint }}
        endpoint={endpoint}
        onRetry={vi.fn()}
      />,
    );

    expect(
      screen.getByText("Could not reach the backend. Start the API and try again."),
    ).toBeInTheDocument();
  });
});
