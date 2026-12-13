import { describe, expect, it } from "vitest";

import {
  calculateArchitectureMetrics,
  getComponentsByType,
  getTechnologyDistribution,
} from "../architecture-overview.utils";

import type {
  ArchitectureComponent,
  ArchitectureRelationship,
} from "../../../types/architecture";

function makeComponent(
  id: string,
  type: ArchitectureComponent["type"],
  technology: string
): ArchitectureComponent {
  return {
    id,
    architectureId: "architecture-1",
    name: `Component ${id}`,
    description: "",
    type,
    technology,
    responsibility: "",
    createdAt: "2026-01-01T00:00:00.000Z",
    updatedAt: "2026-01-01T00:00:00.000Z",
  };
}

function makeRelationship(id: string): ArchitectureRelationship {
  return {
    id,
    architectureId: "architecture-1",
    sourceComponentId: "component-1",
    targetComponentId: "component-2",
    type: "depends-on",
    description: "",
    createdAt: "2026-01-01T00:00:00.000Z",
    updatedAt: "2026-01-01T00:00:00.000Z",
  };
}

const components = [
  makeComponent("1", "user_interface", "React"),
  makeComponent("2", "user_interface", "React"),
  makeComponent("3", "database", "PostgreSQL"),
  makeComponent("4", "database", "postgresql"),
  makeComponent("5", "api", "Node.js"),
];

describe("architecture overview utilities", () => {
  it("calculates summary metrics from architecture data", () => {
    const metrics = calculateArchitectureMetrics(components, [
      makeRelationship("r1"),
      makeRelationship("r2"),
    ]);

    expect(metrics).toEqual({
      totalComponents: 5,
      totalRelationships: 2,
      totalTechnologies: 3,
      totalComponentTypes: 3,
    });
  });

  it("returns zero metrics for an empty architecture", () => {
    expect(calculateArchitectureMetrics([], [])).toEqual({
      totalComponents: 0,
      totalRelationships: 0,
      totalTechnologies: 0,
      totalComponentTypes: 0,
    });
  });

  it("groups components by type", () => {
    const result = getComponentsByType(components);

    expect(result).toEqual([
      { type: "database", label: "Database", count: 2 },
      { type: "user_interface", label: "Frontend", count: 2 },
      { type: "api", label: "API", count: 1 },
    ]);
  });

  it("normalizes technology names when counting", () => {
    const result = getTechnologyDistribution(components);

    expect(result).toContainEqual({
      technology: "PostgreSQL",
      count: 2,
    });
    expect(result).toHaveLength(3);
  });

  it("returns empty lists when no components exist", () => {
    expect(getComponentsByType([])).toEqual([]);
    expect(getTechnologyDistribution([])).toEqual([]);
  });
});
