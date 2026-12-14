import { createBrowserRouter } from "react-router-dom";

import { AppLayout } from "@/app/app-layout";
import { LandingPage } from "@/pages/landing-page";

export function createAppRouter() {
  return createBrowserRouter([
    {
      path: "/",
      element: <AppLayout />,
      children: [{ index: true, element: <LandingPage /> }],
    },
  ]);
}
