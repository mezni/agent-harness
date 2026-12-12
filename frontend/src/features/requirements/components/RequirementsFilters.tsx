
import type {
  RequirementFilters,
  RequirementPriority,
  RequirementStatus,
  RequirementType,
} from "../types/requirement";

interface RequirementsFiltersProps {
  filters: RequirementFilters;
  onFiltersChange: (filters: RequirementFilters) => void;
}

export function RequirementsFilters({
  filters,
  onFiltersChange,
}: RequirementsFiltersProps) {
  function updateFilter<K extends keyof RequirementFilters>(
    key: K,
    value: RequirementFilters[K],
  ) {
    onFiltersChange({
      ...filters,
      [key]: value,
    });
  }

  return (
    <div className="flex flex-col gap-3 rounded-lg border bg-card p-4 lg:flex-row">
      <input
        type="search"
        value={filters.search ?? ""}
        onChange={(event) => updateFilter("search", event.target.value)}
        placeholder="Search by reference, title, or description..."
        aria-label="Search requirements"
        className="h-10 min-w-0 flex-1 rounded-md border bg-background px-3 text-sm outline-none focus:ring-2 focus:ring-ring"
      />

      <select
        value={filters.type ?? "all"}
        onChange={(event) =>
          updateFilter(
            "type",
            event.target.value as RequirementType | "all",
          )
        }
        aria-label="Filter by requirement type"
        className="h-10 rounded-md border bg-background px-3 text-sm"
      >
        <option value="all">All types</option>
        <option value="business">Business</option>
        <option value="functional">Functional</option>
        <option value="non_functional">Non-functional</option>
        <option value="constraint">Constraint</option>
      </select>

      <select
        value={filters.priority ?? "all"}
        onChange={(event) =>
          updateFilter(
            "priority",
            event.target.value as RequirementPriority | "all",
          )
        }
        aria-label="Filter by priority"
        className="h-10 rounded-md border bg-background px-3 text-sm"
      >
        <option value="all">All priorities</option>
        <option value="critical">Critical</option>
        <option value="high">High</option>
        <option value="medium">Medium</option>
        <option value="low">Low</option>
      </select>

      <select
        value={filters.status ?? "all"}
        onChange={(event) =>
          updateFilter(
            "status",
            event.target.value as RequirementStatus | "all",
          )
        }
        aria-label="Filter by status"
        className="h-10 rounded-md border bg-background px-3 text-sm"
      >
        <option value="all">All statuses</option>
        <option value="draft">Draft</option>
        <option value="approved">Approved</option>
        <option value="rejected">Rejected</option>
      </select>
    </div>
  );
}

