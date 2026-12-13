import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";

import { getTechnologyDistribution } from "./architecture-overview.utils";

import type { ArchitectureComponent } from "../../types/architecture";

interface Props {
  components: ArchitectureComponent[];
}

export function TechnologyDistribution({ components }: Props) {
  const technologies = getTechnologyDistribution(components);
  const maxCount = Math.max(...technologies.map((item) => item.count), 1);

  return (
    <Card id="technology-distribution">
      <CardHeader>
        <CardTitle className="text-base">Technology distribution</CardTitle>
      </CardHeader>

      <CardContent>
        {technologies.length === 0 ? (
          <p className="py-6 text-center text-sm text-muted-foreground">
            No technologies have been recorded yet.
          </p>
        ) : (
          <div className="space-y-4">
            {technologies.map((item) => (
              <div key={item.technology} className="space-y-1">
                <div className="flex items-center justify-between gap-2 text-sm">
                  <span className="truncate font-medium">
                    {item.technology}
                  </span>
                  <span className="shrink-0 text-muted-foreground">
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
