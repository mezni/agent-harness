import { useMemo, useState } from "react";
import { ArrowLeft, Plus } from "lucide-react";
import { Link } from "react-router";
import { toast } from "sonner";

import { Button } from "@/components/ui/button";

import { ArchitectureComponentsToolbar } from "./ArchitectureComponentsToolbar";
import { ArchitectureComponentsTable } from "./ArchitectureComponentsTable";
import { ArchitectureComponentsEmptyState } from "./ArchitectureComponentsEmptyState";
import { ArchitectureComponentsLoading } from "./ArchitectureComponentsLoading";
import { ArchitectureComponentDetailsDialog } from "./ArchitectureComponentDetailsDialog";
import { useArchitectureComponents } from "../../hooks/useArchitectureComponents";
import { ArchitectureComponentCreateDialog } from "../component-form/ArchitectureComponentCreateDialog";
import { ArchitectureComponentEditDialog } from "../component-form/ArchitectureComponentEditDialog";
import { ArchitectureComponentDeleteDialog } from "../component-form/ArchitectureComponentDeleteDialog";
import type { ArchitectureComponent } from "../../types/architecture";
import type { ArchitectureComponentFormValues } from "../../schemas/architecture-component.schema";

interface ArchitectureComponentsListProps {
  projectId: string;
}

export function ArchitectureComponentsList({
  projectId,
}: ArchitectureComponentsListProps) {
  const {
    components,
    isLoading,
    createComponent,
    updateComponent,
    deleteComponent,
  } = useArchitectureComponents(projectId);

  const [search, setSearch] = useState("");
  const [type, setType] = useState("all");
  const [selectedComponent, setSelectedComponent] =
    useState<ArchitectureComponent | null>(null);
  const [detailsOpen, setDetailsOpen] = useState(false);
  const [createDialogOpen, setCreateDialogOpen] = useState(false);
  const [editingComponent, setEditingComponent] =
    useState<ArchitectureComponent | null>(null);
  const [deletingComponent, setDeletingComponent] =
    useState<ArchitectureComponent | null>(null);
  const [isDeleting, setIsDeleting] = useState(false);

  const filteredComponents = useMemo(() => {
    const query = search.trim().toLowerCase();

    return components.filter((component) => {
      const matchesSearch =
        !query ||
        component.name.toLowerCase().includes(query) ||
        component.technology.toLowerCase().includes(query);

      const matchesType = type === "all" || component.type === type;

      return matchesSearch && matchesType;
    });
  }, [components, search, type]);

  const handleReset = () => {
    setSearch("");
    setType("all");
  };

  const handleCreateComponent = (
    values: ArchitectureComponentFormValues,
  ) => {
    try {
      createComponent({
        name: values.name,
        type: values.type as ArchitectureComponent["type"],
        technology: values.technology,
        responsibility: values.responsibility,
        description: values.description ?? "",
      });

      toast.success("Component created.");
      setCreateDialogOpen(false);
    } catch {
      toast.error("Unable to create component. Please try again.");
    }
  };

  const handleUpdateComponent = (
    id: string,
    values: ArchitectureComponentFormValues,
  ) => {
    try {
      updateComponent(id, {
        name: values.name,
        type: values.type as ArchitectureComponent["type"],
        technology: values.technology,
        responsibility: values.responsibility,
        description: values.description ?? "",
      });

      toast.success("Component updated.");
      setEditingComponent(null);
    } catch {
      toast.error("Unable to update component. Please try again.");
    }
  };

  const handleDeleteComponent = (id: string) => {
    setIsDeleting(true);

    try {
      const deleted = deleteComponent(id);

      if (!deleted) {
        toast.error("Unable to delete component. Please try again.");
        return;
      }

      toast.success("Component deleted.");
      setDeletingComponent(null);
    } catch {
      toast.error("Unable to delete component. Please try again.");
    } finally {
      setIsDeleting(false);
    }
  };

  return (
    <section className="space-y-6">
      <Link
        to=".."
        className="inline-flex items-center gap-2 text-sm text-muted-foreground hover:text-foreground"
      >
        <ArrowLeft className="h-4 w-4" />
        Back to architecture
      </Link>

      <div className="flex flex-col justify-between gap-4 sm:flex-row sm:items-center">
        <div>
          <h1 className="text-2xl font-semibold tracking-tight">
            Architecture components
          </h1>
          <p className="mt-1 text-sm text-muted-foreground">
            Create, inspect, and maintain the building blocks of this
            solution.
          </p>
        </div>

        <Button onClick={() => setCreateDialogOpen(true)}>
          <Plus className="mr-2 h-4 w-4" />
          Add component
        </Button>
      </div>

      <ArchitectureComponentsToolbar
        search={search}
        onSearchChange={setSearch}
        type={type}
        onTypeChange={setType}
        onReset={handleReset}
      />

      {isLoading ? (
        <ArchitectureComponentsLoading />
      ) : filteredComponents.length > 0 ? (
        <ArchitectureComponentsTable
          components={filteredComponents}
          onView={(component) => {
            setSelectedComponent(component);
            setDetailsOpen(true);
          }}
          onEdit={(component) => {
            setEditingComponent(component);
          }}
          onDelete={(component) => {
            setDeletingComponent(component);
          }}
        />
      ) : (
        <ArchitectureComponentsEmptyState
          isFiltered={Boolean(search.trim() || type !== "all")}
          onAdd={() => setCreateDialogOpen(true)}
          onReset={handleReset}
        />
      )}

      <ArchitectureComponentDetailsDialog
        component={selectedComponent}
        open={detailsOpen}
        onOpenChange={setDetailsOpen}
      />

      <ArchitectureComponentCreateDialog
        open={createDialogOpen}
        onOpenChange={setCreateDialogOpen}
        onSubmit={handleCreateComponent}
      />

      <ArchitectureComponentEditDialog
        component={editingComponent}
        open={Boolean(editingComponent)}
        onOpenChange={(open) => {
          if (!open) setEditingComponent(null);
        }}
        onSubmit={handleUpdateComponent}
      />

      <ArchitectureComponentDeleteDialog
        component={deletingComponent}
        open={Boolean(deletingComponent)}
        isDeleting={isDeleting}
        onOpenChange={(open) => {
          if (!open && !isDeleting) {
            setDeletingComponent(null);
          }
        }}
        onConfirm={handleDeleteComponent}
      />
    </section>
  );
}
