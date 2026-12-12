
import { beforeEach, describe, expect, it } from "vitest";
import { render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import ProjectsPage from "./ProjectsPage";
import { TestWrapper } from "@/test/test-utils";

function renderProjectsPage() {
  return render(
    <TestWrapper>
      <ProjectsPage />
    </TestWrapper>,
  );
}

describe("ProjectsPage", () => {
  beforeEach(() => {
    localStorage.clear();
  });

  it("renders the projects heading", () => {
    renderProjectsPage();

    expect(
      screen.getByRole("heading", { name: /projects/i }),
    ).toBeInTheDocument();
  });

  it("displays the initial projects", () => {
    renderProjectsPage();

    expect(screen.getByText("Customer Portal")).toBeInTheDocument();
    expect(screen.getByText("AI Knowledge Assistant")).toBeInTheDocument();
  });

  it("filters projects by name", async () => {
    const user = userEvent.setup();

    renderProjectsPage();

    const searchInput = screen.getByRole("textbox");

    await user.type(searchInput, "Customer Portal");

    expect(screen.getByText("Customer Portal")).toBeInTheDocument();
    expect(
      screen.queryByText("AI Knowledge Assistant"),
    ).not.toBeInTheDocument();
  });

  it("displays an empty state when no projects match", async () => {
    const user = userEvent.setup();

    renderProjectsPage();

    await user.type(
      screen.getByRole("textbox"),
      "Project that does not exist",
    );

    expect(
      screen.getByText(/no matching projects/i),
    ).toBeInTheDocument();
  });

  it("opens the create project dialog", async () => {
    const user = userEvent.setup();

    renderProjectsPage();

    await user.click(
      screen.getByRole("button", { name: /new project/i }),
    );

    expect(
      screen.getByRole("dialog"),
    ).toBeInTheDocument();

    expect(
      within(screen.getByRole("dialog")).getByText(/project name/i),
    ).toBeInTheDocument();
  });

  it("filters projects by status", async () => {
    const user = userEvent.setup();

    renderProjectsPage();

    await user.click(
      screen.getByRole("button", { name: /^completed$/i }),
    );

    expect(screen.getByText("Payment API")).toBeInTheDocument();
    expect(
      screen.queryByText("Customer Portal"),
    ).not.toBeInTheDocument();
  });

  it("switches between grid and list views", async () => {
    const user = userEvent.setup();

    renderProjectsPage();

    await user.click(
      screen.getByRole("button", { name: /list view/i }),
    );

    expect(
      screen.getByRole("button", { name: /grid view/i }),
    ).toBeInTheDocument();
    expect(
      screen.getByRole("button", { name: /list view/i }),
    ).toHaveAttribute("aria-pressed", "true");
  });
});

