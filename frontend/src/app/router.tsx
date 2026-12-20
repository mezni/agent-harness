
import {
  createBrowserRouter,
  Navigate,
} from "react-router-dom";

import { AppLayout } from "@/components/layout/AppLayout";
import { DashboardPage } from "@/features/dashboard/pages/DashboardPage";

function PlaceholderPage({ title }: { title: string }) {
  return (
    <div>
      <h1 className="text-2xl font-semibold">{title}</h1>
      <p className="mt-2 text-sm text-muted-foreground">
        This module will be implemented in a subsequent development step.
      </p>
    </div>
  );
}

export const router = createBrowserRouter([
  {
    path: "/",
    element: <AppLayout />,
    children: [
      {
        index: true,
        element: <DashboardPage />,
      },
      {
        path: "agents",
        element: <PlaceholderPage title="Agent Management" />,
      },
      {
        path: "workflows",
        element: <PlaceholderPage title="Workflow Management" />,
      },
      {
        path: "executions",
        element: <PlaceholderPage title="Execution Console" />,
      },
      {
        path: "integrations",
        element: <PlaceholderPage title="Enterprise Integrations" />,
      },
      {
        path: "governance",
        element: <PlaceholderPage title="Security & Governance" />,
      },
      {
        path: "observability",
        element: <PlaceholderPage title="Observability" />,
      },
      {
        path: "finops",
        element: <PlaceholderPage title="Cost & FinOps" />,
      },
      {
        path: "analytics",
        element: <PlaceholderPage title="Analytics" />,
      },
      {
        path: "*",
        element: <Navigate to="/" replace />,
      },
    ],
  },
]);

