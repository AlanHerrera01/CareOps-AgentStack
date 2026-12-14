import { createBrowserRouter } from "react-router-dom";

import { AppLayout } from "@/app/app-layout";
import { IncidentDetailPage } from "@/pages/incident-detail-page";
import { IncidentsPage } from "@/pages/incidents-page";
import { LandingPage } from "@/pages/landing-page";
import { ServicesPage } from "@/pages/services-page";

export function createAppRouter() {
  return createBrowserRouter([
    {
      path: "/",
      element: <AppLayout />,
      children: [
        { index: true, element: <LandingPage /> },
        { path: "services", element: <ServicesPage /> },
        { path: "incidents", element: <IncidentsPage /> },
        { path: "incidents/:incidentId", element: <IncidentDetailPage /> },
      ],
    },
  ]);
}
