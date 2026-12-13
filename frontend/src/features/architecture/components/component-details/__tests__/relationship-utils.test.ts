import { describe, expect, it } from "vitest";

import { getComponentRelationships } from "../relationship-utils";

import type { ArchitectureRelationship } from "../../../types/architecture";

function makeRelationship(
  id: string,
  sourceComponentId: string,
  targetComponentId: string,
  type: ArchitectureRelationship["type"]
): ArchitectureRelationship {
  return {
    id,
    architectureId: "architecture-1",
    sourceComponentId,
    targetComponentId,
    type,
    description: "",
    createdAt: "2026-01-01T00:00:00.000Z",
    updatedAt: "2026-01-01T00:00:00.000Z",
  };
}

const relationships: ArchitectureRelationship[] = [
  makeRelationship("r1", "api", "database", "depends-on"),
  makeRelationship("r2", "frontend", "api", "communicates-with"),
  makeRelationship("r3", "worker", "queue", "integrates-with"),
];

describe("getComponentRelationships", () => {
  it("returns outgoing relationships", () => {
    const result = getComponentRelationships("api", relationships);

    expect(result.outgoing).toHaveLength(1);
    expect(result.outgoing[0].targetComponentId).toBe("database");
  });

  it("returns incoming relationships", () => {
    const result = getComponentRelationships("api", relationships);

    expect(result.incoming).toHaveLength(1);
    expect(result.incoming[0].sourceComponentId).toBe("frontend");
  });

  it("does not return unrelated relationships", () => {
    const result = getComponentRelationships("api", relationships);

    expect(result.outgoing).toHaveLength(1);
    expect(result.incoming).toHaveLength(1);
  });

  it("returns empty arrays when no relationships exist", () => {
    const result = getComponentRelationships("unknown", relationships);

    expect(result.outgoing).toEqual([]);
    expect(result.incoming).toEqual([]);
  });
});
