
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { render, screen } from "@testing-library/react";
import {
  MemoryRouter,
  Outlet,
  Route,
  Routes,
} from "react-router";

import ArchitecturePage from "./ArchitecturePage";

interface TestLayoutProps {
  projectId?: string;
  projectName?: string;
}

function TestLayout({
  projectId = "project-1",
  projectName = "Customer Portal",
}: TestLayoutProps) {
  return (
    <Outlet
      context={{
        project: {
          id: projectId,
          name: projectName,
        },
      }}
    />
  );
}

function renderArchitecturePage(
  projectId = "project-1",
  projectName = "Customer Portal"
) {
  return render(
    <MemoryRouter
      initialEntries={[`/projects/${projectId}/architecture`]}
    >
      <Routes>
        <Route
          element={
            <TestLayout
              projectId={projectId}
              projectName={projectName}
            />
          }
        >
          <Route
            path="/projects/:projectId/architecture"
            element={<ArchitecturePage />}
          />
        </Route>
      </Routes>
    </MemoryRouter>
  );
}

describe("ArchitecturePage", () => {
  beforeEach(() => {
    localStorage.clear();
  });

  afterEach(() => {
    vi.restoreAllMocks();
  });

  it("renders the architecture overview", async () => {
    renderArchitecturePage();

    expect(
      await screen.findByRole("heading", {
        name: "Architecture",
      })
    ).toBeInTheDocument();

    expect(
      screen.getByText("Solution Architecture")
    ).toBeInTheDocument();

    expect(
      screen.getByText("Customer Portal")
    ).toBeInTheDocument();
  });

  it("displays the architecture status", async () => {
    renderArchitecturePage();

    expect(await screen.findByText("Draft")).toBeInTheDocument();
  });

  it("displays all seeded architecture components", async () => {
    renderArchitecturePage();

    expect(
      screen.getAllByText("Web Application").length
    ).toBeGreaterThan(0);

    expect(
      screen.getAllByText("Backend API").length
    ).toBeGreaterThan(0);

    expect(
      screen.getAllByText("Main Database").length
    ).toBeGreaterThan(0);

    expect(
      screen.getAllByText("Identity Provider").length
    ).toBeGreaterThan(0);
  });

  it("displays component technologies", async () => {
    renderArchitecturePage();

    expect(
      (await screen.findAllByText(/React, TypeScript/)).length
    ).toBeGreaterThan(0);

    expect(
      screen.getAllByText(/Python, FastAPI/i).length
    ).toBeGreaterThan(0);

    expect(
      screen.getAllByText(/PostgreSQL/i).length
    ).toBeGreaterThan(0);

    expect(
      screen.getAllByText(/OIDC/i).length
    ).toBeGreaterThan(0);
  });

  it("displays architecture relationships", async () => {
    renderArchitecturePage();

    expect(
      await screen.findByText(
        "The web application calls the backend API."
      )
    ).toBeInTheDocument();

    expect(
      screen.getByText(
        "The backend API reads and writes application data."
      )
    ).toBeInTheDocument();

    expect(
      screen.getByText(
        "Users authenticate through the identity provider."
      )
    ).toBeInTheDocument();
  });

  it("loads architecture for the selected project", async () => {
    renderArchitecturePage("project-2", "Inventory Platform");

    expect(
      await screen.findByText("Inventory Platform")
    ).toBeInTheDocument();

    expect(
      screen.getByText("Solution Architecture")
    ).toBeInTheDocument();

    const stored = JSON.parse(
      localStorage.getItem("wasl.architectures") ?? "{}"
    );

    expect(
      stored.architectures.some(
        (architecture: { projectId: string }) =>
          architecture.projectId === "project-2"
      )
    ).toBe(true);
  });

  it("displays an error state when storage is unavailable", async () => {
    vi.spyOn(Storage.prototype, "getItem").mockImplementation(() => {
      throw new Error("Storage unavailable");
    });

    renderArchitecturePage();

    expect(
      await screen.findByText("Unable to load architecture")
    ).toBeInTheDocument();

    expect(
      screen.getByText("Storage unavailable")
    ).toBeInTheDocument();

    expect(
      screen.getByRole("button", { name: /try again/i })
    ).toBeInTheDocument();
  });
});

