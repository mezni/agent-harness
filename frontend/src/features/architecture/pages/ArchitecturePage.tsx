
import { Link, useOutletContext } from "react-router";

import { Card, CardContent } from "@/components/ui/card";
import { AlertCircle, Network } from "lucide-react";

import { useArchitecture } from "../hooks/useArchitecture";
import ArchitectureStatusBadge from "../components/ArchitectureStatusBadge";
import ArchitectureStats from "../components/ArchitectureStats";
import ArchitectureComponentsPreview from "../components/ArchitectureComponentsPreview";
import ArchitectureRelationshipsPreview from "../components/ArchitectureRelationshipsPreview";

interface ProjectContext {
  project: {
    id: string;
    name: string;
  };
}

export default function ArchitecturePage() {
  const { project } = useOutletContext<ProjectContext>();

  const {
    data,
    isLoading,
    error,
    refresh,
  } = useArchitecture(project.id);

  if (isLoading) {
    return (
      <div className="space-y-4">
        <div className="h-8 w-64 animate-pulse rounded bg-muted" />
        <div className="h-28 animate-pulse rounded bg-muted" />
        <div className="h-64 animate-pulse rounded bg-muted" />
      </div>
    );
  }

  if (error || !data) {
    return (
      <Card>
        <CardContent className="flex flex-col items-center gap-3 py-10 text-center">
          <AlertCircle className="size-8 text-destructive" />
          <h2 className="font-semibold">Unable to load architecture</h2>
          <p className="text-sm text-muted-foreground">
            {error ?? "Architecture data is unavailable."}
          </p>
          <button
            type="button"
            onClick={refresh}
            className="text-sm font-medium text-primary underline underline-offset-4"
          >
            Try again
          </button>
        </CardContent>
      </Card>
    );
  }

  const { architecture, components, relationships } = data;

  return (
    <div className="space-y-6">
      <div className="flex flex-col justify-between gap-4 sm:flex-row sm:items-start">
        <div>
          <div className="flex items-center gap-2">
            <Network className="size-5 text-primary" />
            <h1 className="text-2xl font-semibold tracking-tight">
              Architecture
            </h1>
          </div>

          <p className="mt-1 text-sm text-muted-foreground">
            Design and manage the solution architecture for{" "}
            <span className="font-medium text-foreground">
              {project.name}
            </span>
            .
          </p>
        </div>

        <div className="flex items-center gap-3">
          <ArchitectureStatusBadge status={architecture.status} />
          <Link
            to="components"
            className="text-sm font-medium text-primary hover:underline"
          >
            Manage components
          </Link>
        </div>
      </div>

      <Card>
        <CardContent className="space-y-2 p-5">
          <h2 className="text-lg font-semibold">{architecture.name}</h2>
          <p className="text-sm text-muted-foreground">
            {architecture.description}
          </p>
          <p className="text-xs text-muted-foreground">
            Last updated:{" "}
            {new Date(architecture.updatedAt).toLocaleDateString()}
          </p>
        </CardContent>
      </Card>

      <ArchitectureStats
        componentCount={components.length}
        relationshipCount={relationships.length}
      />

      <div className="grid gap-6 xl:grid-cols-2">
        <ArchitectureComponentsPreview components={components} />

        <ArchitectureRelationshipsPreview
          components={components}
          relationships={relationships}
        />
      </div>
    </div>
  );
}

