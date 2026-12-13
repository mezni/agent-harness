import { Link } from "react-router";
import {
  Blocks,
  Layers,
  Network,
  Workflow,
} from "lucide-react";

import {
  Card,
  CardContent,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";

interface ArchitectureSummaryCardsProps {
  totalComponents: number;
  totalRelationships: number;
  totalTechnologies: number;
  totalComponentTypes: number;
}

export function ArchitectureSummaryCards({
  totalComponents,
  totalRelationships,
  totalTechnologies,
  totalComponentTypes,
}: ArchitectureSummaryCardsProps) {
  const metrics = [
    {
      title: "Total components",
      value: totalComponents,
      icon: Layers,
      description: "Architecture components",
      to: "components",
    },
    {
      title: "Relationships",
      value: totalRelationships,
      icon: Network,
      description: "Component connections",
      to: "#relationships-summary",
    },
    {
      title: "Technologies",
      value: totalTechnologies,
      icon: Workflow,
      description: "Distinct technologies",
      to: "#technology-distribution",
    },
    {
      title: "Component types",
      value: totalComponentTypes,
      icon: Blocks,
      description: "Distinct categories",
      to: "#components-by-type",
    },
  ];

  return (
    <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
      {metrics.map((metric) => {
        const Icon = metric.icon;

        return (
          <Link key={metric.title} to={metric.to} className="block">
            <Card className="h-full transition-colors hover:border-primary/50">
              <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                <CardTitle className="text-sm font-medium">
                  {metric.title}
                </CardTitle>

                <Icon className="h-4 w-4 text-muted-foreground" />
              </CardHeader>

              <CardContent>
                <div className="text-2xl font-bold">{metric.value}</div>

                <p className="text-xs text-muted-foreground">
                  {metric.description}
                </p>
              </CardContent>
            </Card>
          </Link>
        );
      })}
    </div>
  );
}
