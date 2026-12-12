
import { Card, CardContent } from "@/components/ui/card";
import {
  Boxes,
  GitBranch,
} from "lucide-react";

interface Props {
  componentCount: number;
  relationshipCount: number;
}

export default function ArchitectureStats({
  componentCount,
  relationshipCount,
}: Props) {
  const stats = [
    {
      label: "Components",
      value: componentCount,
      icon: Boxes,
      description: "Architecture building blocks",
    },
    {
      label: "Relationships",
      value: relationshipCount,
      icon: GitBranch,
      description: "Connections between components",
    },
  ];

  return (
    <div className="grid gap-4 sm:grid-cols-2">
      {stats.map((stat) => {
        const Icon = stat.icon;

        return (
          <Card key={stat.label}>
            <CardContent className="flex items-center gap-4 p-5">
              <div className="rounded-lg bg-primary/10 p-3 text-primary">
                <Icon className="size-5" />
              </div>

              <div>
                <p className="text-sm text-muted-foreground">
                  {stat.label}
                </p>
                <p className="text-2xl font-semibold">
                  {stat.value}
                </p>
                <p className="text-xs text-muted-foreground">
                  {stat.description}
                </p>
              </div>
            </CardContent>
          </Card>
        );
      })}
    </div>
  );
}

