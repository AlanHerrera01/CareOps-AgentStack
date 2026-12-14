import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { renderHook, waitFor } from "@testing-library/react";
import type { ReactNode } from "react";
import { describe, expect, it, vi } from "vitest";

import { useIncident } from "@/hooks/use-incident";
import { useIncidents } from "@/hooks/use-incidents";
import { useServices } from "@/hooks/use-services";
import { incidentDetailFixture, incidentListFixture, serviceListFixture } from "@/test/fixtures";

function createWrapper() {
  const queryClient = new QueryClient({
    defaultOptions: { queries: { retry: false } },
  });

  return function Wrapper({ children }: { children: ReactNode }) {
    return <QueryClientProvider client={queryClient}>{children}</QueryClientProvider>;
  };
}

function jsonResponse(body: unknown): Response {
  return {
    ok: true,
    status: 200,
    json: () => Promise.resolve(body),
  } as unknown as Response;
}

describe("useServices", () => {
  it("loads the service catalog", async () => {
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue(jsonResponse(serviceListFixture)));

    const { result } = renderHook(() => useServices(), { wrapper: createWrapper() });

    await waitFor(() => {
      expect(result.current.isSuccess).toBe(true);
    });
    expect(result.current.data).toEqual(serviceListFixture);
  });
});

describe("useIncidents", () => {
  it("loads incidents with the active filters", async () => {
    const fetchMock = vi.fn().mockResolvedValue(jsonResponse(incidentListFixture));
    vi.stubGlobal("fetch", fetchMock);

    const filters = { severity: "critical", limit: 6, offset: 0 } as const;
    const { result } = renderHook(() => useIncidents(filters), { wrapper: createWrapper() });

    await waitFor(() => {
      expect(result.current.isSuccess).toBe(true);
    });
    expect(result.current.data).toEqual(incidentListFixture);
    expect(fetchMock).toHaveBeenCalledWith(
      "http://localhost:8000/api/v1/incidents?severity=critical&limit=6&offset=0",
      expect.objectContaining({ method: "GET" }),
    );
  });
});

describe("useIncident", () => {
  it("does not fetch without an incident identifier", () => {
    const fetchMock = vi.fn();
    vi.stubGlobal("fetch", fetchMock);

    const { result } = renderHook(() => useIncident(""), { wrapper: createWrapper() });

    expect(result.current.isPending).toBe(true);
    expect(fetchMock).not.toHaveBeenCalled();
  });

  it("loads one incident", async () => {
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue(jsonResponse(incidentDetailFixture)));

    const { result } = renderHook(() => useIncident("inc-2026-0001"), {
      wrapper: createWrapper(),
    });

    await waitFor(() => {
      expect(result.current.isSuccess).toBe(true);
    });
    expect(result.current.data).toEqual(incidentDetailFixture);
  });
});
