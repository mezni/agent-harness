
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { GitBranch } from "lucide-react";

import type {
  ArchitectureComponent,
  ArchitectureRelationship,
} from "../types/architecture";

const relationshipLabels: Record<
  ArchitectureRelationship["type"],
  string
> = {
  synchronous: "Synchronous",
  asynchronous: "Asynchronous",
  data_flow: "Data Flow",
  dependency: "Dependency",
};

interface Props {
  relationships: ArchitectureRelationship[];
  components: ArchitectureComponent[];
}

export default function ArchitectureRelationshipsPreview({
  relationships,
  components,
}: Props) {
  const componentNames = new Map(
    components.map((component) => [component.id, component.name])
  );

  return (
    <Card>
      <CardHeader>
        <CardTitle className="flex items-center gap-2 text-base">
          <GitBranch className="size-4" />
          Component Relationships
        </CardTitle>
        <p className="text-sm text-muted-foreground">
          How architecture components communicate and depend on each other.
        </p>
      </CardHeader>

      <CardContent>
        {relationships.length === 0 ? (
          <p className="py-6 text-center text-sm text-muted-foreground">
            No relationships have been defined yet.
          </p>
        ) : (
          <div className="space-y-3">
            {relationships.map((relationship) => (
              <div
                key={relationship.id}
                className="rounded-lg border p-3"
              >
                <div className="flex flex-wrap items-center gap-2 text-sm">
                  <span className="font-medium">
                    {componentNames.get(relationship.sourceComponentId) ??
                      "Unknown component"}
                  </span>

                  <span className="text-muted-foreground">→</span>

                  <span className="font-medium">
                    {componentNames.get(relationship.targetComponentId) ??
                      "Unknown component"}
                  </span>
                </div>

                <div className="mt-2 flex flex-wrap items-center gap-2">
                  <span className="text-xs text-muted-foreground">
                    {relationshipLabels[relationship.type]}
                  </span>

                  {relationship.protocol && (
                    <span className="text-xs text-muted-foreground">
                      · {relationship.protocol}
                    </span>
                  )}
                </div>

                <p className="mt-2 text-sm text-muted-foreground">
                  {relationship.description}
                </p>
              </div>
            ))}
          </div>
        )}
      </CardContent>
    </Card>
  );
}

