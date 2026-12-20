
import {
  Activity,
  Bot,
  CircleCheck,
  Workflow,
} from "lucide-react";

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { MetricCard } from "../components/MetricCard";
import { WelcomeSection } from "../components/WelcomeSection";

const metrics = [
  {
    title: "Registered Agents",
    value: "0",
    description: "No agents registered yet",
    icon: Bot,
  },
  {
    title: "Active Workflows",
    value: "0",
    description: "No active workflows",
    icon: Workflow,
  },
  {
    title: "Running Executions",
    value: "0",
    description: "No executions running",
    icon: Activity,
  },
  {
    title: "Successful Executions",
    value: "0",
    description: "No completed executions",
    icon: CircleCheck,
  },
];

export function DashboardPage() {
  return (
    <div className="mx-auto max-w-7xl space-y-8">
      <WelcomeSection />

      <section className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        {metrics.map((metric) => (
          <MetricCard key={metric.title} {...metric} />
        ))}
      </section>

      <section className="grid gap-6 xl:grid-cols-2">
        <Card className="shadow-none">
          <CardHeader>
            <CardTitle className="text-base">
              Recent Executions
            </CardTitle>
          </CardHeader>

          <CardContent>
            <div className="flex min-h-48 flex-col items-center justify-center text-center">
              <Activity className="mb-3 size-8 text-zinc-300" />

              <p className="text-sm font-medium">
                No executions yet
              </p>

              <p className="mt-1 text-xs text-muted-foreground">
                Execution activity will appear here.
              </p>
            </div>
          </CardContent>
        </Card>

        <Card className="shadow-none">
          <CardHeader>
            <CardTitle className="text-base">
              Platform Components
            </CardTitle>
          </CardHeader>

          <CardContent>
            <div className="space-y-4">
              {[
                "Agent Runtime",
                "Workflow Engine",
                "Integration Layer",
                "Policy Engine",
                "LLM Gateway",
              ].map((component) => (
                <div
                  key={component}
                  className="flex items-center justify-between border-b pb-3 last:border-0"
                >
                  <span className="text-sm">{component}</span>

                  <span className="text-xs text-muted-foreground">
                    Not initialized
                  </span>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      </section>
    </div>
  );
}

