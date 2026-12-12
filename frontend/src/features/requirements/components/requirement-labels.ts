
import type {
  RequirementPriority,
  RequirementStatus,
  RequirementType,
} from "../types/requirement";

export const requirementTypeLabels: Record<RequirementType, string> = {
  business: "Business",
  functional: "Functional",
  non_functional: "Non-functional",
  constraint: "Constraint",
};

export const requirementPriorityLabels: Record<
  RequirementPriority,
  string
> = {
  critical: "Critical",
  high: "High",
  medium: "Medium",
  low: "Low",
};

export const requirementStatusLabels: Record<
  RequirementStatus,
  string
> = {
  draft: "Draft",
  approved: "Approved",
  rejected: "Rejected",
};

