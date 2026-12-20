
import type { LucideIcon } from "lucide-react";
import { Card, CardContent } from "@/components/ui/card";

interface MetricCardProps {
  title: string;
  value: string;
  description: string;
  icon: LucideIcon;
}

export function MetricCard({
  title,
  value,
  description,
  icon: Icon,
}: MetricCardProps) {
  return (
    <Card className="shadow-none">
      <CardContent className="flex items-start justify-between p-5">
        <div className="space-y-2">
          <p className="text-sm text-muted-foreground">{title}</p>
          <p className="text-3xl font-semibold tracking-tight">
            {value}
          </p>
          <p className="text-xs text-muted-foreground">
            {description}
          </p>
        </div>

        <div className="rounded-lg bg-zinc-100 p-2.5">
          <Icon className="size-5 text-zinc-700" />
        </div>
      </CardContent>
    </Card>
  );
}

