
import { FileText, CheckCircle2, Clock, XCircle } from "lucide-react";

import { Card, CardContent } from "@/components/ui/card";
import type { Requirement } from "../types/requirement";

interface RequirementsStatsProps {
  requirements: Requirement[];
}

export function RequirementsStats({
  requirements,
}: RequirementsStatsProps) {
  const stats = [
    {
      label: "Total requirements",
      value: requirements.length,
      icon: FileText,
    },
    {
      label: "Draft",
      value: requirements.filter((item) => item.status === "draft").length,
      icon: Clock,
    },
    {
      label: "Approved",
      value: requirements.filter((item) => item.status === "approved").length,
      icon: CheckCircle2,
    },
    {
      label: "Rejected",
      value: requirements.filter((item) => item.status === "rejected").length,
      icon: XCircle,
    },
  ];

  return (
    <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
      {stats.map((stat) => {
        const Icon = stat.icon;

        return (
          <Card key={stat.label}>
            <CardContent className="flex items-center justify-between p-5">
              <div>
                <p className="text-sm text-muted-foreground">
                  {stat.label}
                </p>
                <p className="mt-2 text-2xl font-semibold">
                  {stat.value}
                </p>
              </div>

              <div className="rounded-lg bg-muted p-3">
                <Icon className="h-5 w-5 text-muted-foreground" />
              </div>
            </CardContent>
          </Card>
        );
      })}
    </div>
  );
}

