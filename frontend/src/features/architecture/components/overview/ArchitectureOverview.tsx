import { ArchitectureSummaryCards } from "./ArchitectureSummaryCards";
import { ComponentsByType } from "./ComponentsByType";
import { RelationshipSummary } from "./RelationshipSummary";
import { TechnologyDistribution } from "./TechnologyDistribution";
import { calculateArchitectureMetrics } from "./architecture-overview.utils";

import type {
  ArchitectureComponent,
  ArchitectureRelationship,
} from "../../types/architecture";

interface Props {
  components: ArchitectureComponent[];
  relationships: ArchitectureRelationship[];
}

export function ArchitectureOverview({ components, relationships }: Props) {
  const metrics = calculateArchitectureMetrics(components, relationships);

  return (
    <div className="space-y-6">
      <ArchitectureSummaryCards {...metrics} />

      <div className="grid gap-6 lg:grid-cols-3">
        <ComponentsByType components={components} />
        <TechnologyDistribution components={components} />
        <RelationshipSummary relationships={relationships} />
      </div>
    </div>
  );
}
