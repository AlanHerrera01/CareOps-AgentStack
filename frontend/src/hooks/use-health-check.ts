import { useEffect, useState } from "react";

import { getHealth, HealthCheckError } from "@/services/health";
import type { HealthCheckFailureReason, HealthResponse } from "@/types/health";

export type HealthCheckState =
  | { status: "loading" }
  | { status: "online"; health: HealthResponse }
  | { status: "offline"; reason: HealthCheckFailureReason };

export function useHealthCheck() {
  const [attempt, setAttempt] = useState(0);
  const [state, setState] = useState<HealthCheckState>({ status: "loading" });

  useEffect(() => {
    const controller = new AbortController();

    void getHealth(controller.signal)
      .then((health) => {
        if (!controller.signal.aborted) {
          setState({ status: "online", health });
        }
      })
      .catch((error: unknown) => {
        if (controller.signal.aborted) {
          return;
        }

        const reason: HealthCheckFailureReason =
          error instanceof HealthCheckError ? error.reason : "network";
        setState({ status: "offline", reason });
      });

    return () => {
      controller.abort();
    };
  }, [attempt]);

  const retry = () => {
    setState({ status: "loading" });
    setAttempt((value) => value + 1);
  };

  return { state, retry };
}
