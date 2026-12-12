
import { Badge } from "@/components/ui/badge";

import type { RequirementStatus } from "../types/requirement";
import { requirementStatusLabels } from "./requirement-labels";

const statusStyles: Record<RequirementStatus, string> = {
  draft: "border-slate-200 bg-slate-100 text-slate-700",
  approved: "border-green-200 bg-green-50 text-green-700",
  rejected: "border-red-200 bg-red-50 text-red-700",
};

interface RequirementStatusBadgeProps {
  status: RequirementStatus;
}

export function RequirementStatusBadge({
  status,
}: RequirementStatusBadgeProps) {
  return (
    <Badge variant="outline" className={statusStyles[status]}>
      {requirementStatusLabels[status]}
    </Badge>
  );
}

