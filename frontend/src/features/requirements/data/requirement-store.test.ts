
import { beforeEach, describe, expect, it } from "vitest";

import {
  createRequirement,
  deleteRequirement,
  getRequirementById,
  getRequirements,
  updateRequirement,
} from "./requirement-store";

const PROJECT_A = "project-a";
const PROJECT_B = "project-b";

describe("requirement store", () => {
  beforeEach(() => {
    localStorage.clear();
  });

  it("initializes mock requirements for a project", () => {
    const requirements = getRequirements(PROJECT_A);

    expect(requirements).toHaveLength(3);
    expect(
      requirements.every((item) => item.projectId === PROJECT_A),
    ).toBe(true);
  });

  it("isolates requirements between projects", () => {
    const projectARequirements = getRequirements(PROJECT_A);
    const projectBRequirements = getRequirements(PROJECT_B);

    expect(projectARequirements).toHaveLength(3);
    expect(projectBRequirements).toHaveLength(3);

    expect(
      projectARequirements.every((item) => item.projectId === PROJECT_A),
    ).toBe(true);

    expect(
      projectBRequirements.every((item) => item.projectId === PROJECT_B),
    ).toBe(true);
  });

  it("creates a requirement with a generated reference", () => {
    const requirement = createRequirement(PROJECT_A, {
      title: "Audit logging",
      description: "The system must record important user actions.",
      type: "functional",
      priority: "high",
      acceptanceCriteria: [
        "User actions are recorded.",
      ],
    });

    expect(requirement.reference).toBe("REQ-004");
    expect(requirement.status).toBe("draft");
    expect(requirement.projectId).toBe(PROJECT_A);
  });

  it("retrieves a requirement by project and ID", () => {
    const original = getRequirements(PROJECT_A)[0];

    const result = getRequirementById(PROJECT_A, original.id);

    expect(result).toEqual(original);
  });

  it("does not return a requirement belonging to another project", () => {
    const original = getRequirements(PROJECT_A)[0];

    expect(
      getRequirementById(PROJECT_B, original.id),
    ).toBeNull();
  });

  it("updates a requirement and returns approved requirements to draft", () => {
    const original = getRequirements(PROJECT_A).find(
      (item) => item.status === "approved",
    )!;

    const updated = updateRequirement(PROJECT_A, original.id, {
      title: "Updated availability requirement",
      description: "Updated description.",
      type: "non_functional",
      priority: "critical",
      acceptanceCriteria: ["Availability target is verified."],
    });

    expect(updated?.title).toBe("Updated availability requirement");
    expect(updated?.status).toBe("draft");
    expect(updated?.reference).toBe(original.reference);
    expect(updated?.createdAt).toBe(original.createdAt);
  });

  it("does not update a requirement from another project", () => {
    const original = getRequirements(PROJECT_A)[0];

    const result = updateRequirement(PROJECT_B, original.id, {
      title: "Unauthorized update",
      description: "Should not be updated.",
      type: "functional",
      priority: "low",
      acceptanceCriteria: ["Test criterion"],
    });

    expect(result).toBeNull();
  });

  it("deletes a requirement", () => {
    const original = getRequirements(PROJECT_A)[0];

    const deleted = deleteRequirement(PROJECT_A, original.id);

    expect(deleted).toBe(true);
    expect(
      getRequirementById(PROJECT_A, original.id),
    ).toBeNull();
  });

  it("does not delete requirements from another project", () => {
    const original = getRequirements(PROJECT_A)[0];

    expect(
      deleteRequirement(PROJECT_B, original.id),
    ).toBe(false);

    expect(
      getRequirementById(PROJECT_A, original.id),
    ).not.toBeNull();
  });

  it("does not recreate mock requirements after all are deleted", () => {
    const requirements = getRequirements(PROJECT_A);

    requirements.forEach((requirement) => {
      deleteRequirement(PROJECT_A, requirement.id);
    });

    expect(getRequirements(PROJECT_A)).toHaveLength(0);
  });

  it("persists requirements after reading them again", () => {
    const created = createRequirement(PROJECT_A, {
      title: "Data encryption",
      description: "Sensitive information must be encrypted.",
      type: "non_functional",
      priority: "critical",
      acceptanceCriteria: ["Data is encrypted at rest."],
    });

    const persisted = getRequirementById(PROJECT_A, created.id);

    expect(persisted?.title).toBe("Data encryption");
  });
});

