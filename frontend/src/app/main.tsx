import { StrictMode } from "react";
import { createRoot } from "react-dom/client";

import { Failure } from "@/components/Failure";
import { App } from "@/app/App";
import "@/lib/i18n";
import "@/index.css";

const rootElement = document.getElementById("root");

if (!rootElement) {
  throw new Error("Root element not found.");
}

createRoot(rootElement).render(
  <StrictMode>
    <Failure>
      <App />
    </Failure>
  </StrictMode>,
);
