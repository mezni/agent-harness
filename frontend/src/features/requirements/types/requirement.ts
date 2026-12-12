
export type RequirementType =
  | "business"
  | "functional"
  | "non_functional"
  | "constraint";

export type RequirementPriority =
  | "critical"
  | "high"
  | "medium"
  | "low";

export type RequirementStatus =
  | "draft"
  | "approved"
  | "rejected";

export interface Requirement {
  id: string;
  projectId: string;
  reference: string;

  title: string;
  description: string;

  type: RequirementType;
  priority: RequirementPriority;
  status: RequirementStatus;

  rationale?: string;
  acceptanceCriteria: string[];

  createdAt: string;
  updatedAt: string;
}

export interface CreateRequirementInput {
  title: string;
  description: string;
  type: RequirementType;
  priority: RequirementPriority;
  rationale?: string;
  acceptanceCriteria: string[];
}

export interface UpdateRequirementInput {
  title: string;
  description: string;
  type: RequirementType;
  priority: RequirementPriority;
  rationale?: string;
  acceptanceCriteria: string[];
}

export interface RequirementFilters {
  search?: string;
  type?: RequirementType | "all";
  priority?: RequirementPriority | "all";
  status?: RequirementStatus | "all";
}

