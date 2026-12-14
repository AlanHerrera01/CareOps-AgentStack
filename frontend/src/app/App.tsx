import { lazy, Suspense } from "react";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { useTranslation } from "react-i18next";

const client = new QueryClient();
const View =
  import.meta.env.VITE_APP_MODE === "api"
    ? lazy(() => import("@/features/Api"))
    : lazy(() => import("./InteractiveApp"));

export function App() {
  useTranslation();
  return (
    <QueryClientProvider client={client}>
      <Suspense fallback={<div className="skeleton" />}>
        <View />
      </Suspense>
    </QueryClientProvider>
  );
}
