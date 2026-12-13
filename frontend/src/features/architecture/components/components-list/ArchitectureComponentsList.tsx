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
        onView={(component) => console.log("View:", component.id)}
        onEdit={(component) => console.log("Edit:", component.id)}
        onDelete={(component) => console.log("Delete:", component.id)}
      />
    </section>
  );
}