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
import { EditRequirementDialog } from "../components/EditRequirementDialog";
import { DeleteRequirementDialog } from "../components/DeleteRequirementDialog";

import type {
  CreateRequirementInput,
  Requirement,
  RequirementFilters,
  UpdateRequirementInput,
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

export default function RequirementsPage() {
  const { project } = useOutletContext<ProjectContext>();

  // If no project context, show a message and return early
  if (!project) {
    return (
      <div className="py-12 text-center">
        <h2 className="text-xl font-semibold">No project selected</h2>
        <p className="mt-2 text-sm text-muted-foreground">
          Please select or create a project to view its requirements.
        </p>
        <Button onClick={() => window.history.back()}>
          Go back to projects
        </Button>
      </div>
    );
  }

  const {
    requirements,
    isLoading,
    error,
    refresh,
    createRequirement,
    updateRequirement,
    deleteRequirement,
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
  const [editingRequirement, setEditingRequirement] =
    useState<Requirement | null>(null);
  const [editDialogOpen, setEditDialogOpen] = useState(false);
  const [deletingRequirement, setDeletingRequirement] =
    useState<Requirement | null>(null);
  const [deleteDialogOpen, setDeleteDialogOpen] = useState(false);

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

  function handleOpenEdit(requirement: Requirement) {
    setEditingRequirement(requirement);
    setEditDialogOpen(true);
  }

  function handleOpenDelete(requirement: Requirement) {
    setDeletingRequirement(requirement);
    setDeleteDialogOpen(true);
  }

  function handleEditRequirement(
    requirementId: string,
    input: UpdateRequirementInput,
  ) {
    try {
      const updated = updateRequirement(requirementId, input);

      if (!updated) {
        toast.error("Requirement not found.");
        return;
      }

      toast.success(
        `${updated.reference} updated successfully.`,
      );

      setEditDialogOpen(false);
      setEditingRequirement(null);
    } catch {
      toast.error("Unable to update the requirement.");
    }
  }

  function handleDeleteRequirement(requirementId: string) {
    try {
      const deleted = deleteRequirement(requirementId);

      if (!deleted) {
        toast.error("Requirement not found.");
        return;
      }

      toast.success("Requirement deleted successfully.");
      setDeleteDialogOpen(false);
      setDeletingRequirement(null);

      if (selectedRequirement?.id === requirementId) {
        setDetailsOpen(false);
        setSelectedRequirement(null);
      }
    } catch {
      toast.error("Unable to delete the requirement.");
    }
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
          onEdit={handleOpenEdit}
          onDelete={handleOpenDelete}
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

      <EditRequirementDialog
        requirement={editingRequirement}
        open={editDialogOpen}
        onOpenChange={(open) => {
          setEditDialogOpen(open);

          if (!open) {
            setEditingRequirement(null);
          }
        }}
        onSubmit={handleEditRequirement}
      />

      <DeleteRequirementDialog
        requirement={deletingRequirement}
        open={deleteDialogOpen}
        onOpenChange={(open) => {
          setDeleteDialogOpen(open);

          if (!open) {
            setDeletingRequirement(null);
          }
        }}
        onConfirm={handleDeleteRequirement}
      />
    </div>
  );
}