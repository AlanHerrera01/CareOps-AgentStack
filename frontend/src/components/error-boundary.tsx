import { Component, type ErrorInfo, type ReactNode } from "react";

import { Button } from "@/components/ui/button";
import i18n from "@/lib/i18n";

interface ErrorBoundaryProps {
  children: ReactNode;
}

interface ErrorBoundaryState {
  hasError: boolean;
}

export class ErrorBoundary extends Component<ErrorBoundaryProps, ErrorBoundaryState> {
  state: ErrorBoundaryState = { hasError: false };

  static getDerivedStateFromError(): ErrorBoundaryState {
    return { hasError: true };
  }

  componentDidCatch(error: Error, info: ErrorInfo): void {
    // The message is intentionally generic; internals stay out of the UI.
    console.error("Unexpected UI error", error.name, info.componentStack);
  }

  render(): ReactNode {
    if (this.state.hasError) {
      return (
        <div className="bg-background flex min-h-screen items-center justify-center p-6">
          <div className="border-border bg-card w-full max-w-md space-y-4 rounded-xl border p-6 text-center shadow-sm">
            <h1 className="text-foreground text-lg font-semibold">
              {i18n.t("errors.boundaryTitle")}
            </h1>
            <p className="text-muted-foreground text-sm">{i18n.t("errors.boundaryDescription")}</p>
            <Button
              onClick={() => {
                window.location.reload();
              }}
            >
              {i18n.t("errors.reload")}
            </Button>
          </div>
        </div>
      );
    }

    return this.props.children;
  }
}
