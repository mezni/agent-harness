
import { beforeEach, describe, expect, it } from "vitest";
import { render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import {
  MemoryRouter,
  Outlet,
  Route,
  Routes,
} from "react-router";
import RequirementsPage from "./RequirementsPage";

function TestLayout() {
  return (
    <Outlet
      context={{
        project: {
          id: "project-1",
          name: "Test Project",
        },
      }}
    />
  );
}

function renderRequirementsPage() {
  return render(
    <MemoryRouter initialEntries={["/projects/project-1/requirements"]}>
      <Routes>
        <Route element={<TestLayout />}>
          <Route
            path="/projects/:projectId/requirements"
            element={<RequirementsPage />}
          />
        </Route>
      </Routes>
    </MemoryRouter>
  );
}

describe("RequirementsPage", () => {
  beforeEach(() => {
    localStorage.clear();
  });

  it("renders the requirements page and seeded requirements", async () => {
    renderRequirementsPage();

    expect(
      await screen.findByText("User authentication")
    ).toBeInTheDocument();

    expect(screen.getByText("System availability")).toBeInTheDocument();
    expect(
      screen.getByText("Business approval workflow")
    ).toBeInTheDocument();
  });

  it("displays the requirements statistics", async () => {
    renderRequirementsPage();

    expect(await screen.findByText("Total requirements")).toBeInTheDocument();
  });

  it("filters requirements using the search field", async () => {
    const user = userEvent.setup();
    renderRequirementsPage();

    await screen.findByText("User authentication");

    const searchInput = screen.getByPlaceholderText(
      /Search by/i
    );

    await user.type(searchInput, "System availability");

    expect(screen.getByText("System availability")).toBeInTheDocument();
    expect(screen.queryByText("User authentication")).not.toBeInTheDocument();
    expect(
      screen.queryByText("Business approval workflow")
    ).not.toBeInTheDocument();
  });

  it("opens the requirement details", async () => {
    const user = userEvent.setup();
    renderRequirementsPage();

    const requirement = await screen.findByRole("button", {
      name: "User authentication",
    });

    await user.click(requirement);

    expect(
      await screen.findByText(/Requirement details and acceptance criteria./i)
    ).toBeInTheDocument();
  });

  it("creates a requirement", async () => {
    const user = userEvent.setup();
    renderRequirementsPage();

    await screen.findByText("User authentication");

    await user.click(
      screen.getByRole("button", { name: /add requirement/i })
    );

    await user.type(
      screen.getByLabelText(/^Title.*$/i),
      "Audit logging"
    );

    await user.type(
      screen.getByLabelText(/^Description.*$/i),
      "The system must record important user and system activities."
    );

    await user.type(
      screen.getByPlaceholderText(/Acceptance criterion 1/i),
      "Important activities are recorded and searchable."
    );

    await user.click(
      screen.getByRole("button", { name: /create requirement/i })
    );

    await screen.findByText("Audit logging");
  });

  it("deletes a requirement after confirmation", async () => {
    const user = userEvent.setup();
    renderRequirementsPage();

    await screen.findByText("User authentication");

    const row = screen
      .getByText("REQ-001")
      .closest("tr");

    expect(row).not.toBeNull();

    await user.click(
      within(row!).getByRole("button", {
        name: /delete/i,
      })
    );

    await user.click(
      await screen.findByRole("button", {
        name: /delete requirement/i,
      })
    );

    expect(
      screen.queryByText("User authentication")
    ).not.toBeInTheDocument();
  });
});

