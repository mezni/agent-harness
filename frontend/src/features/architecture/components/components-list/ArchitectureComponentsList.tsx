import { useMemo, useState } from "react";
import { ArchitectureComponentsToolbar } from "./ArchitectureComponentsToolbar";
import { ArchitectureComponentsTable } from "./ArchitectureComponentsTable";
import { useArchitecture } from "../hooks/useArchitecture";
import type { ArchitectureComponent } from "../../types/architecture";

interface ArchitectureComponentsListProps {
  projectId: string;
}

export function ArchitectureComponentsList({ projectId }: ArchitectureComponentsListProps) {
  const { data } = useArchitecture(projectId);
  const [search, setSearch] = useState("");
  const [type, setType] = useState("all");
  const [selectedComponent, setSelectedComponent] =
    useState<ArchitectureComponent | null>(null);
  const [detailsOpen, setDetailsOpen] = useState(false);
  const [editingComponent, setEditingComponent] =
    useState<ArchitectureComponent | null>(null);
  const [deletingComponent, setDeletingComponent] =
    useState<ArchitectureComponent | null>(null);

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

  return (
    <section className="space-y-6">
      <ArchitectureComponentsToolbar
        search={search}
        onSearchChange={setSearch}
        type={type}
        onTypeChange={setType}
        onReset={() => {
          setSearch("");
          setType("all");
        }}
      />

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

      {editingComponent && (
        <p className="text-sm text-muted-foreground">
          Editing: {editingComponent.name}
        </p>
      )}

      {deletingComponent && (
        <p className="text-sm text-muted-foreground">
          Selected for deletion: {deletingComponent.name}
        </p>
      )}

      <ArchitectureComponentDetailsDialog
        component={selectedComponent}
        open={detailsOpen}
        onOpenChange={setDetailsOpen}
      />
    </section>
  );
}