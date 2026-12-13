import { useMemo, useState } from "react";
import { ArchitectureComponentsToolbar } from "./ArchitectureComponentsToolbar";
import { ArchitectureComponentsTable } from "./ArchitectureComponentsTable";
import { useArchitecture } from "../hooks/useArchitecture";

interface ArchitectureComponentsListProps {
  projectId: string;
}

export function ArchitectureComponentsList({ projectId }: ArchitectureComponentsListProps) {
  const { data, isLoading, error, refresh } = useArchitecture(projectId);
  const [search, setSearch] = useState("");
  const [type, setType] = useState("all");

  const filteredComponents = useMemo(() => {
    if (!data) return [];

    const { components } = data;

    return components.filter((component) => {
      const query = search.trim().toLowerCase();

      const matchesSearch =
        !query ||
        component.name.toLowerCase().includes(query) ||
        component.technology.toLowerCase().includes(query);

      const matchesType =
        type === "all" || component.type === type;

      return matchesSearch && matchesType;
    });
  }, [search, type, components]);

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
        isLoading={isLoading}
        error={error}
      />
    </section>
  );
}