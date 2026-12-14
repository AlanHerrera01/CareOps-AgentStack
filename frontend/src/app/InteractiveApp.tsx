import { lazy } from "react";
import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";
import { Shell } from "./layouts/Shell";
import { Demo } from "./providers/Demo";
import { paths } from "./router/routes";
const Dashboard = lazy(() => import("@/features/dashboard/Dashboard"));
const Login = lazy(() => import("@/features/auth/Login"));
const Graph = lazy(() => import("@/features/agents/Graph"));
const Incidents = lazy(() => import("@/features/incidents/Incidents"));
const Detail = lazy(() => import("@/features/incidents/Detail"));
const Services = lazy(() => import("@/features/services/Services"));
const Impact = lazy(() => import("@/features/impact/Impact"));
const Recovery = lazy(() => import("@/features/recovery/Recovery"));
const Audit = lazy(() => import("@/features/audit/Audit"));
const Settings = lazy(() => import("@/features/settings/Settings"));
const Simulator = lazy(() => import("@/features/simulator/Simulator"));
const Api = lazy(() => import("@/features/Api"));
export default function InteractiveApp() {
  const pages = [
    <Dashboard />,
    <Incidents />,
    <Graph />,
    <Services />,
    <Graph services />,
    <Impact />,
    <Recovery />,
    <Recovery approval />,
    <Impact continuity />,
    <Audit />,
    <Dashboard report />,
    <Simulator />,
    <Settings />,
  ];
  return (
    <BrowserRouter>
      <Demo>
        <Routes>
          <Route path="/api-status" element={<Api />} />
          <Route path="/login" element={<Login />} />
          <Route element={<Shell />}>
            {paths.map((p, j) => (
              <Route key={p} path={"/" + p} element={pages[j]} />
            ))}
            <Route path="/incidents/:id" element={<Detail />} />
          </Route>
          <Route
            path="*"
            element={
              <Navigate replace to={localStorage.getItem("remember") ? "/dashboard" : "/login"} />
            }
          />
        </Routes>
      </Demo>
    </BrowserRouter>
  );
}
