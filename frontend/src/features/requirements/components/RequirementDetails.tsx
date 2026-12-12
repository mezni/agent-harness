
import { CalendarDays, FileText, Target } from "lucide-react";

import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";

import type { Requirement } from "../types/requirement";
import {
  requirementPriorityLabels,
  requirementTypeLabels,
} from "./requirement-labels";
import { RequirementStatusBadge } from "./RequirementStatusBadge";

interface RequirementDetailsProps {
  requirement: Requirement | null;
  open: boolean;
  onOpenChange: (open: boolean) => void;
}

function formatDate(value: string) {
  const date = new Date(value);

  if (Number.isNaN(date.getTime())) {
    return "—";
  }

  return new Intl.DateTimeFormat(undefined, {
    dateStyle: "medium",
    timeStyle: "short",
  }).format(date);
}

export function RequirementDetails({
  requirement,
  open,
  onOpenChange,
}: RequirementDetailsProps) {
  if (!requirement) {
    return null;
  }

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="max-h-[90vh] overflow-y-auto sm:max-w-2xl">
        <DialogHeader>
          <div className="flex flex-wrap items-center gap-2">
            <span className="rounded-md bg-muted px-2 py-1 text-xs font-semibold">
              {requirement.reference}
            </span>
            <RequirementStatusBadge status={requirement.status} />
          </div>

          <DialogTitle className="pt-2">
            {requirement.title}
          </DialogTitle>

          <DialogDescription>
            Requirement details and acceptance criteria.
          </DialogDescription>
        </DialogHeader>

        <div className="space-y-6">
          <section className="grid gap-4 rounded-lg border p-4 sm:grid-cols-3">
            <div>
              <p className="text-xs text-muted-foreground">Type</p>
              <p className="mt-1 text-sm font-medium">
                {requirementTypeLabels[requirement.type]}
              </p>
            </div>

            <div>
              <p className="text-xs text-muted-foreground">Priority</p>
              <p className="mt-1 text-sm font-medium">
                {requirementPriorityLabels[requirement.priority]}
              </p>
            </div>

            <div>
              <p className="text-xs text-muted-foreground">Status</p>
              <div className="mt-1">
                <RequirementStatusBadge status={requirement.status} />
              </div>
            </div>
          </section>

          <section className="space-y-2">
            <div className="flex items-center gap-2">
              <FileText className="h-4 w-4 text-muted-foreground" />
              <h3 className="text-sm font-semibold">Description</h3>
            </div>

            <p className="whitespace-pre-wrap text-sm leading-6 text-muted-foreground">
              {requirement.description}
            </p>
          </section>

          {requirement.rationale && (
            <section className="space-y-2">
              <h3 className="text-sm font-semibold">
                Business rationale
              </h3>
              <p className="whitespace-pre-wrap text-sm leading-6 text-muted-foreground">
                {requirement.rationale}
              </p>
            </section>
          )}

          <section className="space-y-3">
            <div className="flex items-center gap-2">
              <Target className="h-4 w-4 text-muted-foreground" />
              <h3 className="text-sm font-semibold">
                Acceptance criteria
              </h3>
            </div>

            {requirement.acceptanceCriteria.length > 0 ? (
              <ol className="space-y-2">
                {requirement.acceptanceCriteria.map((criterion, index) => (
                  <li
                    key={`${index}-${criterion}`}
                    className="flex gap-3 rounded-md bg-muted/50 p-3 text-sm"
                  >
                    <span className="font-medium text-muted-foreground">
                      {index + 1}.
                    </span>
                    <span>{criterion}</span>
                  </li>
                ))}
              </ol>
            ) : (
              <p className="text-sm text-muted-foreground">
                No acceptance criteria defined.
              </p>
            )}
          </section>

          <section className="grid gap-3 border-t pt-4 sm:grid-cols-2">
            <div className="flex items-start gap-2">
              <CalendarDays className="mt-0.5 h-4 w-4 text-muted-foreground" />
              <div>
                <p className="text-xs text-muted-foreground">Created</p>
                <p className="text-sm">{formatDate(requirement.createdAt)}</p>
              </div>
            </div>

            <div className="flex items-start gap-2">
              <CalendarDays className="mt-0.5 h-4 w-4 text-muted-foreground" />
              <div>
                <p className="text-xs text-muted-foreground">Last updated</p>
                <p className="text-sm">{formatDate(requirement.updatedAt)}</p>
              </div>
            </div>
          </section>
        </div>
      </DialogContent>
    </Dialog>
  );
}

