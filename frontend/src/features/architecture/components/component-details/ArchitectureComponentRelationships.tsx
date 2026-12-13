import {
  ArrowLeft,
  ArrowLeftRight,
  ArrowRight,
  Pencil,
  Plus,
  Plug,
  Trash2,
} from "lucide-react";

import { Button } from "@/components/ui/button";

import type { ArchitectureRelationship } from "../../types/architecture";

interface Props {
  componentId: string;
  relationships: ArchitectureRelationship[];
  componentNames: Record<string, string>;
  onAdd?: () => void;
  onEdit?: (relationship: ArchitectureRelationship) => void;
  onDelete?: (relationship: ArchitectureRelationship) => void;
}

const relationshipLabels: Record<
  ArchitectureRelationship["type"],
  { source: string; target: string }
> = {
  synchronous: {
    source: "Synchronously calls",
    target: "Synchronously called by",
  },
  asynchronous: {
    source: "Asynchronously messages",
    target: "Asynchronously messaged by",
  },
  data_flow: {
    source: "Sends data to",
    target: "Receives data from",
  },
  dependency: {
    source: "Depends on",
    target: "Required by",
  },
};

function RelationshipIcon({
  type,
  isSource,
}: {
  type: ArchitectureRelationship["type"];
  isSource: boolean;
}) {
  switch (type) {
    case "synchronous":
    case "asynchronous":
      return <ArrowLeftRight className="h-4 w-4 shrink-0" />;
    case "data_flow":
    case "dependency":
      return isSource ? (
        <ArrowRight className="h-4 w-4 shrink-0" />
      ) : (
        <ArrowLeft className="h-4 w-4 shrink-0" />
      );
    default:
      return <Plug className="h-4 w-4 shrink-0" />;
  }
}

export function ArchitectureComponentRelationships({
  componentId,
  relationships,
  componentNames,
  onAdd,
  onEdit,
  onDelete,
}: Props) {
  const relatedRelationships = relationships.filter(
    (relationship) =>
      relationship.sourceComponentId === componentId ||
      relationship.targetComponentId === componentId
  );

  return (
    <section className="rounded-lg border p-6">
      <div className="mb-5 flex flex-wrap items-center justify-between gap-3">
        <h2 className="text-lg font-semibold">
          Architecture relationships
        </h2>

        {onAdd && (
          <Button variant="outline" onClick={onAdd}>
            <Plus className="mr-2 h-4 w-4" />
            Add relationship
          </Button>
        )}
      </div>

      {relatedRelationships.length === 0 ? (
        <p className="text-sm text-muted-foreground">
          No relationships have been defined for this component.
        </p>
      ) : (
        <div className="space-y-4">
          {relatedRelationships.map((relationship) => {
            const isSource =
              relationship.sourceComponentId === componentId;

            const otherComponentId = isSource
              ? relationship.targetComponentId
              : relationship.sourceComponentId;

            const componentName =
              componentNames[otherComponentId] ?? "Unknown component";

            const label = relationshipLabels[relationship.type];

            return (
              <div
                key={relationship.id}
                className="flex items-start gap-3 rounded-md border p-4"
              >
                <RelationshipIcon
                  type={relationship.type}
                  isSource={isSource}
                />

                <div className="min-w-0 flex-1">
                  <p className="text-sm font-medium">
                    {isSource ? label.source : label.target}
                  </p>

                  <p className="text-sm text-muted-foreground">
                    {componentName}
                  </p>

                  {relationship.protocol && (
                    <p className="mt-2 text-xs text-muted-foreground">
                      Protocol: {relationship.protocol}
                    </p>
                  )}

                  {relationship.description && (
                    <p className="mt-2 text-sm">
                      {relationship.description}
                    </p>
                  )}
                </div>

                {(onEdit || onDelete) && (
                  <div className="flex shrink-0 gap-1">
                    {onEdit && (
                      <Button
                        variant="ghost"
                        size="icon"
                        aria-label="Edit relationship"
                        onClick={() => onEdit(relationship)}
                      >
                        <Pencil className="h-4 w-4" />
                      </Button>
                    )}

                    {onDelete && (
                      <Button
                        variant="ghost"
                        size="icon"
                        aria-label="Delete relationship"
                        onClick={() => onDelete(relationship)}
                      >
                        <Trash2 className="h-4 w-4" />
                      </Button>
                    )}
                  </div>
                )}
              </div>
            );
          })}
        </div>
      )}
    </section>
  );
}
