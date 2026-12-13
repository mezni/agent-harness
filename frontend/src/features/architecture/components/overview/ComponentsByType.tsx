import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";

import {
  getComponentsByType,
} from "./architecture-overview.utils";

import type { ArchitectureComponent } from "../../types/architecture";

interface Props {
  components: ArchitectureComponent[];
}

export function ComponentsByType({ components }: Props) {
  const typeCounts = getComponentsByType(components);
  const maxCount = Math.max(...typeCounts.map((item) => item.count), 1);

  return (
    <Card id="components-by-type">
      <CardHeader>
        <CardTitle className="text-base">Components by type</CardTitle>
      </CardHeader>

      <CardContent>
        {typeCounts.length === 0 ? (
          <p className="py-6 text-center text-sm text-muted-foreground">
            No components have been added yet.
          </p>
        ) : (
          <div className="space-y-4">
            {typeCounts.map((item) => (
              <div key={item.type} className="space-y-1">
                <div className="flex items-center justify-between text-sm">
                  <span className="font-medium">{item.label}</span>
                  <span className="text-muted-foreground">
                    {item.count}
                  </span>
                </div>

                <div className="h-2 overflow-hidden rounded-full bg-muted">
                  <div
                    className="h-full rounded-full bg-primary"
                    style={{
                      width: `${(item.count / maxCount) * 100}%`,
                    }}
                  />
                </div>
              </div>
            ))}
          </div>
        )}
      </CardContent>
    </Card>
  );
}
