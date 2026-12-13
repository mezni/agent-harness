import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";

import { relationshipTypeLabels } from "../component-details/relationship-utils";

import type {
  ArchitectureRelationship,
  ArchitectureRelationshipType,
} from "../../types/architecture";

const relationshipTypes: ArchitectureRelationshipType[] = [
  "depends-on",
  "communicates-with",
  "integrates-with",
  "contains",
];

interface Props {
  relationships: ArchitectureRelationship[];
}

export function RelationshipSummary({ relationships }: Props) {
  const counts = relationshipTypes.map((type) => ({
    type,
    label: relationshipTypeLabels[type],
    count: relationships.filter(
      (relationship) => relationship.type === type
    ).length,
  }));

  return (
    <Card id="relationships-summary">
      <CardHeader>
        <CardTitle className="text-base">Architecture relationships</CardTitle>
      </CardHeader>

      <CardContent>
        {relationships.length === 0 ? (
          <p className="py-6 text-center text-sm text-muted-foreground">
            No relationships have been defined yet.
          </p>
        ) : (
          <div className="space-y-3">
            {counts.map((item) => (
              <div
                key={item.type}
                className="flex items-center justify-between rounded-md border px-3 py-2 text-sm"
              >
                <span className="font-medium">{item.label}</span>
                <span className="text-muted-foreground">{item.count}</span>
              </div>
            ))}
          </div>
        )}
      </CardContent>
    </Card>
  );
}
