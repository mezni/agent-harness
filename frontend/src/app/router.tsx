
import {
  createBrowserRouter,
  Navigate,
} from "react-router";

import AppLayout from "@/components/layout/AppLayout";
import DashboardPage from "@/features/dashboard/DashboardPage";
import ProjectsPage from "@/features/projects/ProjectsPage";

import ProjectWorkspaceLayout from "@/features/projects/details/ProjectWorkspaceLayout";
import ProjectOverviewPage from "@/features/projects/details/pages/ProjectOverviewPage";
import ProjectModulePage from "@/features/projects/details/pages/ProjectModulePage";
import ArchitecturePage from "@/features/architecture/pages/ArchitecturePage";
import ArchitectureComponentsPage from "@/features/architecture/pages/ArchitectureComponentsPage";
import ArchitectureComponentDetailsPage from "@/features/architecture/pages/ArchitectureComponentDetailsPage";
import RequirementsPage from "@/features/requirements/pages/RequirementsPage";

import PlaceholderPage from "@/pages/PlaceholderPage";

const router = createBrowserRouter([
  {
    path: "/",
    element: <AppLayout />,
    children: [
      {
        index: true,
        element: <Navigate to="/dashboard" replace />,
      },
      {
        path: "dashboard",
        element: <DashboardPage />,
      },
      {
        path: "projects",
        element: <ProjectsPage />,
      },
      {
        path: "projects/:projectId",
        element: <ProjectWorkspaceLayout />,
        children: [
          {
            index: true,
            element: <Navigate to="overview" replace />,
          },
          {
            path: "overview",
            element: <ProjectOverviewPage />,
          },
          {
            path: "requirements",
            element: <RequirementsPage />,
          },
          {
            path: "architecture",
            element: <ArchitecturePage />,
          },
          {
            path: "architecture/components",
            element: <ArchitectureComponentsPage />,
          },
          {
            path: "architecture/components/:componentId",
            element: <ArchitectureComponentDetailsPage />,
          },
          {
            path: "security",
            element: (
              <ProjectModulePage
                title="Security"
                description="Assess security risks and controls."
              />
            ),
          },
          {
            path: "costing",
            element: (
              <ProjectModulePage
                title="Costing"
                description="Estimate and manage solution costs."
              />
            ),
          },
          {
            path: "documents",
            element: (
              <ProjectModulePage
                title="Documents"
                description="Manage project architecture deliverables."
              />
            ),
          },
        ],
      },
      {
        path: "requirements",
        element: (
          <PlaceholderPage
            title="Requirements"
            description="Capture and manage project requirements."
          />
        ),
      },
      {
        path: "architecture",
        element: (
          <PlaceholderPage
            title="Architecture"
            description="Design and manage solution architecture."
          />
        ),
      },
      {
        path: "security",
        element: (
          <PlaceholderPage
            title="Security"
            description="Review solution security."
          />
        ),
      },
      {
        path: "costing",
        element: (
          <PlaceholderPage
            title="Costing"
            description="Estimate solution costs."
          />
        ),
      },
      {
        path: "documents",
        element: (
          <PlaceholderPage
            title="Documents"
            description="Manage architecture deliverables."
          />
        ),
      },
      {
        path: "settings",
        element: (
          <PlaceholderPage
            title="Settings"
            description="Configure your workspace."
          />
        ),
      },
      {
        path: "*",
        element: (
          <PlaceholderPage
            title="Page not found"
            description="The requested page does not exist."
          />
        ),
      },
    ],
  },
]);

export default router;

