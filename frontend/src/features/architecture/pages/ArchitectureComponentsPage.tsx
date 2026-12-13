import { useParams } from "react-router";

import { ArchitectureComponentsList } from "../components/components-list";

export default function ArchitectureComponentsPage() {
  const { projectId } = useParams<{ projectId: string }>();

  if (!projectId) {
    return (
      <div className="space-y-4 p-6">
        <h1 className="text-xl font-semibold">
          Architecture components
        </h1>
        <p className="text-muted-foreground">
          A project is required to manage architecture components.
        </p>
      </div>
    );
  }

  return <ArchitectureComponentsList projectId={projectId} />;
}
