
import { Badge } from "@/components/ui/badge";

export function WelcomeSection() {
  return (
    <section className="flex flex-col justify-between gap-4 sm:flex-row sm:items-center">
      <div>
        <h1 className="text-2xl font-semibold tracking-tight">
          Platform Overview
        </h1>

        <p className="mt-1 text-sm text-muted-foreground">
          Monitor your agents, workflows and execution environment.
        </p>
      </div>

      <Badge variant="outline" className="w-fit gap-2 bg-white">
        <span className="size-2 rounded-full bg-emerald-500" />
        Local environment
      </Badge>
    </section>
  );
}

