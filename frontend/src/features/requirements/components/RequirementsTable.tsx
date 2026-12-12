
import { CalendarDays } from "lucide-react";

import type { Requirement } from "../types/requirement";
import {
  requirementPriorityLabels,
  requirementTypeLabels,
} from "./requirement-labels";
import { RequirementStatusBadge } from "./RequirementStatusBadge";

interface RequirementsTableProps {
  requirements: Requirement[];
  onView: (requirement: Requirement) => void;
  onEdit: (requirement: Requirement) => void;
  onDelete: (requirement: Requirement) => void;
}

function formatDate(value: string) {
  const date = new Date(value);

  if (Number.isNaN(date.getTime())) {
    return "—";
  }

  return new Intl.DateTimeFormat(undefined, {
    year: "numeric",
    month: "short",
    day: "numeric",
  }).format(date);
}

const priorityStyles = {
  critical: "font-semibold text-red-700",
  high: "font-medium text-orange-700",
  medium: "text-amber-700",
  low: "text-slate-600",
};

export function RequirementsTable({
  requirements,
  onView,
  onEdit,
  onDelete,
}: RequirementsTableProps) {
  if (requirements.length === 0) {
    return (
      <div className="rounded-lg border border-dashed py-12 text-center">
        <p className="font-medium">No requirements found</p>
        <p className="mt-1 text-sm text-muted-foreground">
          Try changing your search or filter criteria.
        </p>
      </div>
    );
  }

  return (
    <div className="overflow-hidden rounded-lg border bg-card">
      <div className="overflow-x-auto">
        <table className="w-full text-left text-sm">
          <thead className="border-b bg-muted/50 text-muted-foreground">
            <tr>
              <th className="px-4 py-3 font-medium">Reference</th>
              <th className="px-4 py-3 font-medium">Requirement</th>
              <th className="px-4 py-3 font-medium">Type</th>
              <th className="px-4 py-3 font-medium">Priority</th>
              <th className="px-4 py-3 font-medium">Status</th>
              <th className="px-4 py-3 font-medium">Updated</th>
              <th className="px-4 py-3 text-right font-medium">Actions</th>
            </tr>
          </thead>

          <tbody className="divide-y">
            {requirements.map((requirement) => (
              <tr
                key={requirement.id}
                className="transition-colors hover:bg-muted/30"
              >
                <td className="whitespace-nowrap px-4 py-4 font-medium">
                  {requirement.reference}
                </td>

                <td className="min-w-64 px-4 py-4">
                  <button
                    type="button"
                    onClick={() => onView(requirement)}
                    className="text-left font-medium hover:text-primary hover:underline"
                  >
                    {requirement.title}
                  </button>
                  <p className="mt-1 line-clamp-2 text-xs text-muted-foreground">
                    {requirement.description}
                  </p>
                </td>

                <td className="whitespace-nowrap px-4 py-4">
                  {requirementTypeLabels[requirement.type]}
                </td>

                <td className="whitespace-nowrap px-4 py-4">
                  <span className={priorityStyles[requirement.priority]}>
                    {requirementPriorityLabels[requirement.priority]}
                  </span>
                </td>

                <td className="whitespace-nowrap px-4 py-4">
                  <RequirementStatusBadge status={requirement.status} />
                </td>

                <td className="whitespace-nowrap px-4 py-4 text-muted-foreground">
                  <span className="inline-flex items-center gap-2">
                    <CalendarDays className="h-3.5 w-3.5" />
                    {formatDate(requirement.updatedAt)}
                  </span>
                </td>

                <td className="whitespace-nowrap px-4 py-4 text-right">
  <div className="inline-flex items-center gap-3">
    <button
      type="button"
      onClick={() => onEdit(requirement)}
      className="text-sm font-medium text-primary hover:underline"
      aria-label={`Edit ${requirement.reference}`}
    >
      Edit
    </button>

    <button
      type="button"
      onClick={() => onDelete(requirement)}
      className="text-sm font-medium text-destructive hover:underline"
      aria-label={`Delete ${requirement.reference}`}
    >
      Delete
    </button>
  </div>
</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <div className="border-t px-4 py-3 text-xs text-muted-foreground">
        Showing {requirements.length} requirement
        {requirements.length === 1 ? "" : "s"}
      </div>
    </div>
  );
}

