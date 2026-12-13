
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Boxes } from "lucide-react";
import { Link } from "react-router";

import type { ArchitectureComponent } from "../types/architecture";

const typeLabels: Record<ArchitectureComponent["type"], string> = {
  user_interface: "User Interface",
  api: "API",
  service: "Service",
  database: "Database",
  message_broker: "Message Broker",
  external_system: "External System",
  infrastructure: "Infrastructure",
};

interface Props {
  components: ArchitectureComponent[];
}

export default function ArchitectureComponentsPreview({
  components,
}: Props) {
  return (
    <Card>
      <CardHeader>
        <CardTitle className="flex items-center gap-2 text-base">
          <Boxes className="size-4" />
          Architecture Components
        </CardTitle>
        <p className="text-sm text-muted-foreground">
          Main building blocks of this solution.
        </p>
      </CardHeader>

      <CardContent>
        {components.length === 0 ? (
          <p className="py-6 text-center text-sm text-muted-foreground">
            No components have been added yet.
          </p>
        ) : (
          <div className="divide-y">
            {components.map((component) => (
              <div
                key={component.id}
                className="flex flex-col gap-2 py-4 sm:flex-row sm:items-start sm:justify-between"
              >
                <div className="min-w-0">
                  <Link
                    to={`components/${component.id}`}
                    className="font-medium hover:underline"
                  >
                    {component.name}
                  </Link>
                  <p className="mt-1 text-sm text-muted-foreground">
                    {component.responsibility}
                  </p>
                  <p className="mt-2 text-xs text-muted-foreground">
                    Technology: {component.technology}
                  </p>
                </div>

                <Badge variant="secondary" className="w-fit shrink-0">
                  {typeLabels[component.type]}
                </Badge>
              </div>
            ))}
          </div>
        )}
      </CardContent>
    </Card>
  );
}

