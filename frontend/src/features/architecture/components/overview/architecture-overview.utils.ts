import type {
  ArchitectureComponent,
  ArchitectureComponentType,
  ArchitectureRelationship,
} from "../../types/architecture";

export const architectureComponentTypeLabels: Record<
  ArchitectureComponentType,
  string
> = {
  user_interface: "Frontend",
  api: "API",
  service: "Service",
  database: "Database",
  message_broker: "Integration",
  external_system: "External System",
  infrastructure: "Infrastructure",
};

export function calculateArchitectureMetrics(
  components: ArchitectureComponent[],
  relationships: ArchitectureRelationship[]
) {
  const technologies = new Set(
    components
      .map((component) => component.technology.trim().toLowerCase())
      .filter(Boolean)
  );

  const componentTypes = new Set(
    components.map((component) => component.type).filter(Boolean)
  );

  return {
    totalComponents: components.length,
    totalRelationships: relationships.length,
    totalTechnologies: technologies.size,
    totalComponentTypes: componentTypes.size,
  };
}

export interface ComponentTypeCount {
  type: ArchitectureComponentType;
  label: string;
  count: number;
}

export function getComponentsByType(
  components: ArchitectureComponent[]
): ComponentTypeCount[] {
  const counts = new Map<ArchitectureComponentType, number>();

  components.forEach((component) => {
    counts.set(component.type, (counts.get(component.type) ?? 0) + 1);
  });

  return Array.from(counts.entries())
    .map(([type, count]) => ({
      type,
      label: architectureComponentTypeLabels[type],
      count,
    }))
    .sort((a, b) => b.count - a.count || a.label.localeCompare(b.label));
}

export interface TechnologyCount {
  technology: string;
  count: number;
}

export function getTechnologyDistribution(
  components: ArchitectureComponent[]
): TechnologyCount[] {
  const counts = new Map<string, TechnologyCount>();

  components.forEach((component) => {
    const technology = component.technology.trim();

    if (!technology) return;

    const key = technology.toLowerCase();
    const existing = counts.get(key);

    counts.set(key, {
      technology: existing?.technology ?? technology,
      count: (existing?.count ?? 0) + 1,
    });
  });

  return Array.from(counts.values()).sort(
    (a, b) =>
      b.count - a.count ||
      a.technology.localeCompare(b.technology)
  );
}
