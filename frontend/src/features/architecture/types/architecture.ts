
export type ArchitectureStatus =
  | "draft"
  | "in_review"
  | "approved";

export type ArchitectureComponentType =
  | "user_interface"
  | "api"
  | "service"
  | "database"
  | "message_broker"
  | "external_system"
  | "infrastructure";

export type ArchitectureRelationshipType =
  | "depends-on"
  | "communicates-with"
  | "contains"
  | "integrates-with";

export interface Architecture {
  id: string;
  projectId: string;
  name: string;
  description: string;
  status: ArchitectureStatus;
  createdAt: string;
  updatedAt: string;
}

export interface ArchitectureComponent {
  id: string;
  architectureId: string;
  name: string;
  description: string;
  type: ArchitectureComponentType;
  technology: string;
  responsibility: string;
  createdAt: string;
  updatedAt: string;
}

export interface ArchitectureRelationship {
  id: string;
  architectureId: string;
  sourceComponentId: string;
  targetComponentId: string;
  type: ArchitectureRelationshipType;
  description: string;
  protocol?: string;
  createdAt: string;
  updatedAt: string;
}

export interface CreateArchitectureInput {
  name: string;
  description: string;
}

export interface UpdateArchitectureInput {
  name: string;
  description: string;
  status: ArchitectureStatus;
}

export interface CreateArchitectureComponentInput {
  name: string;
  description: string;
  type: ArchitectureComponentType;
  technology: string;
  responsibility: string;
}

export interface UpdateArchitectureComponentInput
  extends CreateArchitectureComponentInput {}

export interface CreateArchitectureRelationshipInput {
  sourceComponentId: string;
  targetComponentId: string;
  type: ArchitectureRelationshipType;
  description: string;
  protocol?: string;
}

export interface ArchitectureOverview {
  architecture: Architecture;
  components: ArchitectureComponent[];
  relationships: ArchitectureRelationship[];
}

