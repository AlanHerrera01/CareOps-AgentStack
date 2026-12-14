import { Component, type ReactNode } from "react";
import { tr } from "@/lib/text";
export class Failure extends Component<{ children: ReactNode }> {
  state = { failed: false };
  static getDerivedStateFromError() {
    return { failed: true };
  }
  render() {
    return this.state.failed ? (
      <main role="alert">
        <h1>{tr("No se pudo cargar la vista")}</h1>
        <button
          className="btn"
          onClick={() => {
            window.location.reload();
          }}
        >
          {tr("Reintentar")}
        </button>
      </main>
    ) : (
      this.props.children
    );
  }
}
