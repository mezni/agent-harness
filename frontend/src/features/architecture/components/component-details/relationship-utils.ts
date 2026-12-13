import type {
  ArchitectureRelationship,
  ArchitectureRelationshipType,
} from "../../types/architecture";

export function getComponentRelationships(
  componentId: string,
  relationships: ArchitectureRelationship[]
) {
  return {
    outgoing: relationships.filter(
      (relationship) => relationship.sourceComponentId === componentId
    ),
    incoming: relationships.filter(
      (relationship) => relationship.targetComponentId === componentId
    ),
  };
}

export const relationshipTypeLabels: Record<
  ArchitectureRelationshipType,
  string
> = {
  "depends-on": "Depends on",
  "communicates-with": "Communicates with",
  contains: "Contains",
  "integrates-with": "Integrates with",
};
