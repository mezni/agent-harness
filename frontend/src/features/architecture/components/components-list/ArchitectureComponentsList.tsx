import { useMemo, useState, useNavigate } from "react";
import { ArchitectureComponentsToolbar } from "./ArchitectureComponentsToolbar";
import { ArchitectureComponentsTable } from "./ArchitectureComponentsTable";
import { ArchitectureComponentsEmptyState } from "./ArchitectureComponentsEmptyState";
import { ArchitectureComponentsLoading } from "./ArchitectureComponentsLoading";
import { useArchitecture } from "../hooks/useArchitecture";
import type { ArchitectureComponent } from "../../types/architecture";

interface ArchitectureComponentsListProps {
  projectId: string;
  isLoading: boolean;
  onAdd: () => void;
}

export function ArchitectureComponentsList({
  projectId,
  isLoading,
  onAdd,
}: ArchitectureComponentsListProps) {
  const { data, isLoading: hookIsLoading, refresh } = useArchitecture(projectId);

  // Use the prop isLoading if provided, otherwise fall back to hook state
  const effectiveIsLoading = isLoading ?? hookIsLoading;

  const [search, setSearch] = useState("");
  const [type, setType] = useState("all");
  const [selectedComponent, setSelectedComponent] =
    useState<ArchitectureComponent | null>(null);
  const [detailsOpen, setDetailsOpen] = useState(false);
  const [editingComponent, setEditingComponent] =
    useState<ArchitectureComponent | null>(null);
  const [deletingComponent, setDeletingComponent] =
    useState<ArchitectureComponent | null>(null);
  const [isDeleting, setIsDeleting] = useState(false);
  const [createDialogOpen, setCreateDialogOpen] = useState(false);

  const filteredComponents = useMemo(() => {
    if (!data) return [];

    const dataComponents = data?.components ?? [];

    return dataComponents.filter(
      (component: ArchitectureComponent) => {
      const query = search.trim().toLowerCase();

      const matchesSearch =
        !query ||
        component.name.toLowerCase().includes(query) ||
        component.technology.toLowerCase().includes(query);

      const matchesType =
        type === "all" || component.type === type;

      return matchesSearch && matchesType;
    });
  }, [search, type]);

  const handleReset = () => {
    setSearch("");
    setType("all");
  };

  const handleUpdateComponent = (
    id: string,
    values: ArchitectureComponentFormValues,
  ) => {
    // Placeholder: close the dialog after successful update
    // The actual store operation will be implemented when the API is verified
    setEditingComponent(null);
  };

  const handleDeleteComponent = async (id: string) => {
    setIsDeleting(true);
    try {
      // TODO: Call the existing delete operation from the architecture store
      // e.g., await deleteArchitectureComponent(id);
      setEditingComponent(null);
    } catch (error) {
      // Error reported, dialog stays open
    } finally {
      setIsDeleting(false);
    }
  };

  return (
    <section className="space-y-6">
      <ArchitectureComponentsToolbar
        search={search}
        onSearchChange={setSearch}
        type={type}
        onTypeChange={setType}
        onReset={handleReset}
      />

      {effectiveIsLoading ? (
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
            setIsDeleting(true);
          }}
        />
      ) : (
        <ArchitectureComponentsEmptyState
          isFiltered={Boolean(search.trim() || type !== "all")}
          onAdd={onAdd}
          onReset={handleReset}
        />
      )}
    </section>

    <ArchitectureComponentEditDialog
      component={editingComponent}
      open={Boolean(editingComponent)}
      onOpenChange={(open) => {
        if (!open) setEditingComponent(null);
      }}
      onSubmit={handleUpdateComponent}
    />
  );
}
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
  );
}
