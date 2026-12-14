import { render, screen } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { App } from "@/app/app";
import i18n from "@/lib/i18n";

vi.mock("@/hooks/use-health", () => ({
  useHealth: () => ({
    isPending: false,
    isError: false,
    data: { status: "healthy", service: "careops-api", version: "0.1.0" },
    refetch: vi.fn(),
  }),
}));

describe("App", () => {
  beforeEach(async () => {
    await i18n.changeLanguage("en");
    window.history.pushState({}, "", "/");
  });

  it("renders the shell, backend status and footer", () => {
    render(<App />);

    expect(screen.getByText("CareOps AI")).toBeInTheDocument();
    expect(screen.getAllByText("AWS Hackathon Edition")).toHaveLength(2);
    expect(screen.getByText("Backend online")).toBeInTheDocument();
    expect(
      screen.getByText("CareOps AI · Synthetic data. No real patient information."),
    ).toBeInTheDocument();
  });
});
