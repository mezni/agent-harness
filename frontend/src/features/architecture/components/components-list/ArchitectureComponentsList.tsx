
import { ArchitectureComponentsToolbar } from "./ArchitectureComponentsToolbar";
import { ArchitectureComponentsTable } from "./ArchitectureComponentsTable";

export function ArchitectureComponentsList() {
  return (
    <section className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-xl font-semibold">
            Architecture Components
          </h2>
          <p className="mt-1 text-sm text-muted-foreground">
            Manage the components that make up your solution architecture.
          </p>
        </div>
      </div>

      <ArchitectureComponentsToolbar />

      <ArchitectureComponentsTable />
    </section>
  );
}

