import { useMemo, useState } from "react";
import { ArchitectureComponentsToolbar } from "./ArchitectureComponentsToolbar";
import { ArchitectureComponentsTable } from "./ArchitectureComponentsTable";
import { ArchitectureComponentsEmptyState } from "./ArchitectureComponentsEmptyState";
import { ArchitectureComponentsLoading } from "./ArchitectureComponentsLoading";
import { ArchitectureComponentDetailsDialog } from "./ArchitectureComponentDetailsDialog";
import { useArchitectureComponents } from "../../hooks/useArchitectureComponents";
import { ArchitectureComponentEditDialog } from "../component-form/ArchitectureComponentEditDialog";
import { ArchitectureComponentDeleteDialog } from "../component-form/ArchitectureComponentDeleteDialog";
import type { ArchitectureComponent } from "../../types/architecture";
import type { ArchitectureComponentFormValues } from "../../schemas/architecture-component.schema";

interface ArchitectureComponentsListProps {
  projectId: string;
  isLoading?: boolean;
  onAdd: () => void;
}

export function ArchitectureComponentsList({
  projectId,
  isLoading,
  onAdd,
}: ArchitectureComponentsListProps) {
  const {
    components,
    isLoading: hookIsLoading,
    updateComponent,
    deleteComponent,
  } = useArchitectureComponents(projectId);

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

  const handleUpdateComponent = (
    id: string,
    values: ArchitectureComponentFormValues,
  ) => {
    updateComponent(id, {
      name: values.name,
      type: values.type as ArchitectureComponent["type"],
      technology: values.technology,
      responsibility: values.responsibility,
      description: values.description ?? "",
    });

    setEditingComponent(null);
  };

  const handleDeleteComponent = (id: string) => {
    setIsDeleting(true);

    try {
      deleteComponent(id);
      setDeletingComponent(null);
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
          }}
        />
      ) : (
        <ArchitectureComponentsEmptyState
          isFiltered={Boolean(search.trim() || type !== "all")}
          onAdd={onAdd}
          onReset={handleReset}
        />
      )}

      <ArchitectureComponentDetailsDialog
        component={selectedComponent}
        open={detailsOpen}
        onOpenChange={setDetailsOpen}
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
