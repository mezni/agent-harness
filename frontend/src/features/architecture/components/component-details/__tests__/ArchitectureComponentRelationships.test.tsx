import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import { ArchitectureComponentRelationships } from "../ArchitectureComponentRelationships";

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

const componentNames = {
  api: "API Gateway",
  database: "PostgreSQL",
  frontend: "Web App",
  worker: "Worker",
  queue: "Queue",
};

describe("ArchitectureComponentRelationships", () => {
  it("displays an empty state when there are no relationships", () => {
    render(
      <ArchitectureComponentRelationships
        componentId="api"
        relationships={[]}
        componentNames={componentNames}
      />
    );

    expect(
      screen.getByText(
        "No relationships have been defined for this component."
      )
    ).toBeInTheDocument();
  });

  it("displays the target of an outgoing relationship", () => {
    render(
      <ArchitectureComponentRelationships
        componentId="api"
        relationships={[
          makeRelationship("r1", "api", "database", "depends-on"),
        ]}
        componentNames={componentNames}
      />
    );

    expect(screen.getByText("Outgoing relationships")).toBeInTheDocument();
    expect(screen.getAllByText("Depends on").length).toBeGreaterThan(0);
    expect(screen.getByText("PostgreSQL")).toBeInTheDocument();
  });

  it("displays the source of an incoming relationship", () => {
    render(
      <ArchitectureComponentRelationships
        componentId="api"
        relationships={[
          makeRelationship(
            "r2",
            "frontend",
            "api",
            "communicates-with"
          ),
        ]}
        componentNames={componentNames}
      />
    );

    expect(screen.getByText("Incoming relationships")).toBeInTheDocument();
    expect(screen.getAllByText("Communicates with").length).toBeGreaterThan(0);
    expect(screen.getByText("Web App")).toBeInTheDocument();
  });

  it("does not display unrelated relationships", () => {
    render(
      <ArchitectureComponentRelationships
        componentId="api"
        relationships={[
          makeRelationship("r1", "api", "database", "depends-on"),
          makeRelationship("r3", "worker", "queue", "integrates-with"),
        ]}
        componentNames={componentNames}
      />
    );

    expect(screen.queryByText("Worker")).not.toBeInTheDocument();
    expect(screen.queryByText("Queue")).not.toBeInTheDocument();
  });
});
