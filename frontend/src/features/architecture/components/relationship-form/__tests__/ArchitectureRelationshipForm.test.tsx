import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";

import { ArchitectureRelationshipForm } from "../ArchitectureRelationshipForm";

const availableComponents = [
  { id: "api", name: "API Gateway" },
  { id: "database", name: "PostgreSQL" },
  { id: "queue", name: "Message Queue" },
];

describe("ArchitectureRelationshipForm", () => {
  function renderForm(
    overrides: Partial<
      React.ComponentProps<typeof ArchitectureRelationshipForm>
    > = {}
  ) {
    const onSubmit = vi.fn();
    const onCancel = vi.fn();

    render(
      <ArchitectureRelationshipForm
        currentComponentId="api"
        availableComponents={availableComponents}
        onSubmit={onSubmit}
        onCancel={onCancel}
        {...overrides}
      />
    );

    return { onSubmit, onCancel };
  }

  it("excludes the current component from the related component options", () => {
    renderForm();

    expect(
      screen.queryByRole("option", { name: "API Gateway" })
    ).not.toBeInTheDocument();

    expect(
      screen.getByRole("option", { name: "PostgreSQL" })
    ).toBeInTheDocument();
  });

  it("requires a related component before submitting", async () => {
    const user = userEvent.setup();
    const { onSubmit } = renderForm();

    const submitButton = screen.getByRole("button", {
      name: "Add relationship",
    });

    expect(submitButton).toBeDisabled();

    await user.click(submitButton);

    expect(onSubmit).not.toHaveBeenCalled();
  });

  it("defaults the relationship type to depends-on", () => {
    renderForm();

    expect(
      screen.getByLabelText("Relationship type *")
    ).toHaveValue("depends-on");
  });

  it("submits the selected relationship type", async () => {
    const user = userEvent.setup();
    const { onSubmit } = renderForm();

    await user.selectOptions(
      screen.getByLabelText("Related component *"),
      "database"
    );

    await user.selectOptions(
      screen.getByLabelText("Relationship type *"),
      "communicates-with"
    );

    await user.type(
      screen.getByLabelText("Description"),
      "Reads and writes data."
    );

    await user.click(
      screen.getByRole("button", { name: "Add relationship" })
    );

    expect(onSubmit).toHaveBeenCalledWith({
      sourceComponentId: "api",
      targetComponentId: "database",
      type: "communicates-with",
      description: "Reads and writes data.",
      protocol: undefined,
    });
  });

  it("invokes onCancel when cancel is clicked", async () => {
    const user = userEvent.setup();
    const { onCancel } = renderForm();

    await user.click(screen.getByRole("button", { name: "Cancel" }));

    expect(onCancel).toHaveBeenCalledTimes(1);
  });
});
