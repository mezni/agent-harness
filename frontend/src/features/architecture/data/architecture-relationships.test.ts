import { beforeEach, describe, expect, it } from "vitest";

import {
  createArchitectureRelationship,
  deleteArchitectureRelationship,
  getArchitectureOverview,
  initializeArchitecture,
  updateArchitectureRelationship,
} from "./architecture-store";

import type { CreateArchitectureRelationshipInput } from "../types/architecture";

describe("Architecture relationship store", () => {
  beforeEach(() => {
    localStorage.clear();
    initializeArchitecture("project-1");
    initializeArchitecture("project-2");
  });

  function getComponentIds(): [string, string] {
    const { components } = getArchitectureOverview("project-1");

    return [components[0].id, components[1].id];
  }

  function buildInput(
    overrides: Partial<CreateArchitectureRelationshipInput> = {}
  ): CreateArchitectureRelationshipInput {
    const [sourceComponentId, targetComponentId] = getComponentIds();

    return {
      sourceComponentId,
      targetComponentId,
      type: "dependency",
      description: "Requires the other component.",
      protocol: "REST",
      ...overrides,
    };
  }

  it("creates a relationship for a project", () => {
    const relationship = createArchitectureRelationship(
      "project-1",
      buildInput()
    );

    const overview = getArchitectureOverview("project-1");

    expect(overview.relationships).toContainEqual(relationship);
    expect(relationship.architectureId).toBe(
      overview.architecture.id
    );
    expect(relationship.type).toBe("dependency");
    expect(relationship.protocol).toBe("REST");
  });

  it("allows a relationship without an optional protocol", () => {
    const relationship = createArchitectureRelationship(
      "project-1",
      buildInput({ protocol: undefined })
    );

    expect(relationship.protocol).toBeUndefined();
  });

  it("rejects a relationship between a component and itself", () => {
    const [componentId] = getComponentIds();

    expect(() =>
      createArchitectureRelationship(
        "project-1",
        buildInput({
          sourceComponentId: componentId,
          targetComponentId: componentId,
        })
      )
    ).toThrow(/itself/i);
  });

  it("rejects an unknown target component", () => {
    expect(() =>
      createArchitectureRelationship(
        "project-1",
        buildInput({ targetComponentId: "missing-component" })
      )
    ).toThrow(/target component not found/i);
  });

  it("updates a relationship without changing its identity", () => {
    const original = createArchitectureRelationship(
      "project-1",
      buildInput()
    );

    const updated = updateArchitectureRelationship(
      "project-1",
      original.id,
      buildInput({
        type: "asynchronous",
        description: "Sends events.",
        protocol: "AMQP",
      })
    );

    expect(updated.id).toBe(original.id);
    expect(updated.createdAt).toBe(original.createdAt);
    expect(updated.type).toBe("asynchronous");
    expect(updated.protocol).toBe("AMQP");
  });

  it("deletes a relationship", () => {
    const relationship = createArchitectureRelationship(
      "project-1",
      buildInput()
    );

    expect(deleteArchitectureRelationship("project-1", relationship.id)).toBe(
      true
    );

    expect(
      getArchitectureOverview("project-1").relationships.some(
        (item) => item.id === relationship.id
      )
    ).toBe(false);
  });

  it("does not delete a relationship belonging to another project", () => {
    const relationship = createArchitectureRelationship(
      "project-1",
      buildInput()
    );

    expect(deleteArchitectureRelationship("project-2", relationship.id)).toBe(
      false
    );

    expect(
      getArchitectureOverview("project-1").relationships.some(
        (item) => item.id === relationship.id
      )
    ).toBe(true);
  });
});
