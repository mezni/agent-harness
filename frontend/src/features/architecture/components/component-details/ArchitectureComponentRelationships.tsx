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

import {
  getComponentRelationships,
  relationshipTypeLabels,
} from "./relationship-utils";

import type { ArchitectureRelationship } from "../../types/architecture";

interface Props {
  componentId: string;
  relationships: ArchitectureRelationship[];
  componentNames: Record<string, string>;
  onAdd?: () => void;
  onEdit?: (relationship: ArchitectureRelationship) => void;
  onDelete?: (relationship: ArchitectureRelationship) => void;
}

const directionLabels: Record<
  ArchitectureRelationship["type"],
  { outgoing: string; incoming: string }
> = {
  "depends-on": {
    outgoing: "Depends on",
    incoming: "Required by",
  },
  "communicates-with": {
    outgoing: "Communicates with",
    incoming: "Communicates with",
  },
  contains: {
    outgoing: "Contains",
    incoming: "Contained by",
  },
  "integrates-with": {
    outgoing: "Integrates with",
    incoming: "Integrated with by",
  },
};

function RelationshipIcon({
  type,
  isOutgoing,
}: {
  type: ArchitectureRelationship["type"];
  isOutgoing: boolean;
}) {
  switch (type) {
    case "communicates-with":
      return <ArrowLeftRight className="h-4 w-4 shrink-0" />;
    case "integrates-with":
      return <Plug className="h-4 w-4 shrink-0" />;
    case "depends-on":
    case "contains":
    default:
      return isOutgoing ? (
        <ArrowRight className="h-4 w-4 shrink-0" />
      ) : (
        <ArrowLeft className="h-4 w-4 shrink-0" />
      );
  }
}

interface GroupProps {
  title: string;
  direction: "outgoing" | "incoming";
  relationships: ArchitectureRelationship[];
  componentNames: Record<string, string>;
  onEdit?: (relationship: ArchitectureRelationship) => void;
  onDelete?: (relationship: ArchitectureRelationship) => void;
}

function RelationshipGroup({
  title,
  direction,
  relationships,
  componentNames,
  onEdit,
  onDelete,
}: GroupProps) {
  if (relationships.length === 0) return null;

  return (
    <div className="space-y-3">
      <h3 className="text-sm font-medium text-muted-foreground">
        {title}
      </h3>

      {relationships.map((relationship) => {
        const isOutgoing = direction === "outgoing";

        const otherComponentId = isOutgoing
          ? relationship.targetComponentId
          : relationship.sourceComponentId;

        const componentName =
          componentNames[otherComponentId] ?? "Unknown component";

        return (
          <div
            key={relationship.id}
            className="flex items-start gap-3 rounded-md border p-4"
          >
            <RelationshipIcon
              type={relationship.type}
              isOutgoing={isOutgoing}
            />

            <div className="min-w-0 flex-1">
              <p className="text-sm font-medium">
                {isOutgoing
                  ? directionLabels[relationship.type].outgoing
                  : directionLabels[relationship.type].incoming}
              </p>

              <p className="text-sm text-muted-foreground">
                {componentName}
              </p>

              <p className="mt-1 text-xs text-muted-foreground">
                {relationshipTypeLabels[relationship.type]}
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
  );
}

export function ArchitectureComponentRelationships({
  componentId,
  relationships,
  componentNames,
  onAdd,
  onEdit,
  onDelete,
}: Props) {
  const { outgoing, incoming } = getComponentRelationships(
    componentId,
    relationships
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

      {outgoing.length === 0 && incoming.length === 0 ? (
        <p className="text-sm text-muted-foreground">
          No relationships have been defined for this component.
        </p>
      ) : (
        <div className="space-y-6">
          <RelationshipGroup
            title="Outgoing relationships"
            direction="outgoing"
            relationships={outgoing}
            componentNames={componentNames}
            onEdit={onEdit}
            onDelete={onDelete}
          />

          <RelationshipGroup
            title="Incoming relationships"
            direction="incoming"
            relationships={incoming}
            componentNames={componentNames}
            onEdit={onEdit}
            onDelete={onDelete}
          />
        </div>
      )}
    </section>
  );
}
