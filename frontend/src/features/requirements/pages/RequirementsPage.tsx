
import { useMemo, useState } from "react";
import { useOutletContext } from "react-router";
import { toast } from "sonner";
import { Plus } from "lucide-react";

import { Button } from "@/components/ui/button";
import { useRequirements } from "../hooks/useRequirements";
import { RequirementsStats } from "../components/RequirementsStats";
import { RequirementsFilters } from "../components/RequirementsFilters";
import { RequirementsTable } from "../components/RequirementsTable";
import { CreateRequirementDialog } from "../components/CreateRequirementDialog";
import { RequirementDetails } from "../components/RequirementDetails";

import type {
  CreateRequirementInput,
  Requirement,
  RequirementFilters,
} from "../types/requirement";

interface ProjectContext {
  project: {
    id: string;
    name: string;
  };
}

function filterRequirements(
  requirements: Requirement[],
  filters: RequirementFilters,
) {
  const search = filters.search?.trim().toLowerCase() ?? "";

  return requirements.filter((requirement) => {
    const matchesSearch =
      !search ||
      requirement.reference.toLowerCase().includes(search) ||
      requirement.title.toLowerCase().includes(search) ||
      requirement.description.toLowerCase().includes(search);

    const matchesType =
      !filters.type ||
      filters.type === "all" ||
      requirement.type === filters.type;

    const matchesPriority =
      !filters.priority ||
      filters.priority === "all" ||
      requirement.priority === filters.priority;

    const matchesStatus =
      !filters.status ||
      filters.status === "all" ||
      requirement.status === filters.status;

    return (
      matchesSearch &&
      matchesType &&
      matchesPriority &&
      matchesStatus
    );
  });
}

export function RequirementsPage() {
  const { project } = useOutletContext<ProjectContext>();

  const {
    requirements,
    isLoading,
    error,
    refresh,
    createRequirement,
  } = useRequirements(project.id);

  const [filters, setFilters] = useState<RequirementFilters>({
    search: "",
    type: "all",
    priority: "all",
    status: "all",
  });
  const [createDialogOpen, setCreateDialogOpen] = useState(false);
  const [selectedRequirement, setSelectedRequirement] =
    useState<Requirement | null>(null);
  const [detailsOpen, setDetailsOpen] = useState(false);

  const filteredRequirements = useMemo(
    () => filterRequirements(requirements, filters),
    [requirements, filters],
  );

  function handleCreateRequirement(input: CreateRequirementInput) {
    try {
      const created = createRequirement(input);

      toast.success(`${created.reference} created successfully.`);
      setCreateDialogOpen(false);
    } catch {
      toast.error("Unable to create the requirement.");
    }
  }

  function handleViewRequirement(requirement: Requirement) {
    setSelectedRequirement(requirement);
    setDetailsOpen(true);
  }

  if (isLoading) {
    return (
      <div className="py-12 text-center text-sm text-muted-foreground">
        Loading requirements...
      </div>
    );
  }

  if (error) {
    return (
      <div
        role="alert"
        className="rounded-lg border border-red-200 bg-red-50 p-6"
      >
        <p className="font-medium text-red-800">
          Unable to load requirements
        </p>
        <p className="mt-1 text-sm text-red-700">{error}</p>
        <button
          type="button"
          onClick={refresh}
          className="mt-3 text-sm font-medium text-red-800 underline"
        >
          Try again
        </button>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-col justify-between gap-4 sm:flex-row sm:items-start">
        <div>
          <h1 className="text-2xl font-semibold tracking-tight">
            Requirements
          </h1>
          <p className="mt-1 text-sm text-muted-foreground">
            Capture and manage requirements for{" "}
            <span className="font-medium text-foreground">
              {project.name}
            </span>
            .
          </p>
        </div>

        <Button onClick={() => setCreateDialogOpen(true)}>
          <Plus className="mr-2 h-4 w-4" />
          Add requirement
        </Button>
      </div>

      <RequirementsStats requirements={requirements} />

      <section className="space-y-4">
        <div>
          <h2 className="text-lg font-semibold">All requirements</h2>
          <p className="mt-1 text-sm text-muted-foreground">
            Search and filter the requirements associated with this project.
          </p>
        </div>

        <RequirementsFilters
          filters={filters}
          onFiltersChange={setFilters}
        />

        <RequirementsTable
          requirements={filteredRequirements}
          onView={handleViewRequirement}
        />
      </section>

      <CreateRequirementDialog
        open={createDialogOpen}
        onOpenChange={setCreateDialogOpen}
        onSubmit={handleCreateRequirement}
      />

      <RequirementDetails
        requirement={selectedRequirement}
        open={detailsOpen}
        onOpenChange={setDetailsOpen}
      />
    </div>
  );
}

