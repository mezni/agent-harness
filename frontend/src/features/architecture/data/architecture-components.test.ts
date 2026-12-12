
import { beforeEach, describe, expect, it } from "vitest";

import {
  createArchitectureComponent,
  deleteArchitectureComponent,
  getArchitectureOverview,
  initializeArchitecture,
  updateArchitectureComponent,
} from "./architecture-store";

import type { CreateArchitectureComponentInput } from "../types/architecture";

const validInput: CreateArchitectureComponentInput = {
  name: "Notification Service",
  description: "Handles application notifications.",
  type: "service",
  technology: "Python",
  responsibility: "Sends notifications to users.",
};

describe("Architecture component store", () => {
  beforeEach(() => {
    localStorage.clear();
    initializeArchitecture("project-1");
    initializeArchitecture("project-2");
  });

  it("creates a component for a project", () => {
    const component = createArchitectureComponent(
      "project-1",
      validInput
    );

    expect(component.name).toBe("Notification Service");
    expect(component.architectureId).toBe(
      getArchitectureOverview("project-1").architecture.id
    );

    expect(
      getArchitectureOverview("project-1").components
    ).toHaveLength(5);
  });

  it("trims component input values", () => {
    const component = createArchitectureComponent("project-1", {
      ...validInput,
      name: "  Notification Service  ",
    });

    expect(component.name).toBe("Notification Service");
  });

  it("rejects invalid component data", () => {
    expect(() =>
      createArchitectureComponent("project-1", {
        ...validInput,
        name: "AB",
      })
    ).toThrow(/name must be between/i);
  });

  it("updates a component without changing its identity", () => {
    const original = getArchitectureOverview(
      "project-1"
    ).components[0];

    const updated = updateArchitectureComponent(
      "project-1",
      original.id,
      {
        name: "Updated Web Application",
        description: "Updated frontend description.",
        type: "user_interface",
        technology: "React and TypeScript",
        responsibility: "Provides the updated customer experience.",
      }
    );

    expect(updated.id).toBe(original.id);
    expect(updated.createdAt).toBe(original.createdAt);
    expect(updated.name).toBe("Updated Web Application");
  });

  it("does not update a component belonging to another project", () => {
    const component = getArchitectureOverview(
      "project-1"
    ).components[0];

    expect(() =>
      updateArchitectureComponent(
        "project-2",
        component.id,
        validInput
      )
    ).toThrow("Architecture component not found.");
  });

  it("deletes a component and its related relationships", () => {
    const overview = getArchitectureOverview("project-1");
    const component = overview.components[0];

    expect(overview.relationships).toHaveLength(3);

    const deleted = deleteArchitectureComponent(
      "project-1",
      component.id
    );

    expect(deleted).toBe(true);

    const updatedOverview = getArchitectureOverview("project-1");

    expect(
      updatedOverview.components.some(
        (item) => item.id === component.id
      )
    ).toBe(false);

    expect(updatedOverview.relationships).toHaveLength(1);
  });

  it("does not delete a component belonging to another project", () => {
    const component = getArchitectureOverview(
      "project-1"
    ).components[0];

    expect(
      deleteArchitectureComponent("project-2", component.id)
    ).toBe(false);

    expect(
      getArchitectureOverview("project-1").components
    ).toHaveLength(4);
  });

  it("returns false when deleting an unknown component", () => {
    expect(
      deleteArchitectureComponent(
        "project-1",
        "unknown-component"
      )
    ).toBe(false);
  });
});

