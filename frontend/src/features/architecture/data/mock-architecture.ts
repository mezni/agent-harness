
import type {
  Architecture,
  ArchitectureComponent,
  ArchitectureRelationship,
} from "../types/architecture";

export function createMockArchitecture(
  projectId: string
): Architecture {
  const now = new Date().toISOString();

  return {
    id: `architecture-${projectId}`,
    projectId,
    name: "Solution Architecture",
    description:
      "High-level architecture for the customer portal solution.",
    status: "draft",
    createdAt: now,
    updatedAt: now,
  };
}

export function createMockComponents(
  architectureId: string
): ArchitectureComponent[] {
  const now = new Date().toISOString();

  return [
    {
      id: `${architectureId}-component-1`,
      architectureId,
      name: "Web Application",
      description: "Browser-based user interface.",
      type: "user_interface",
      technology: "React, TypeScript",
      responsibility: "Provides the customer-facing user experience.",
      createdAt: now,
      updatedAt: now,
    },
    {
      id: `${architectureId}-component-2`,
      architectureId,
      name: "Backend API",
      description: "Application API and business logic.",
      type: "api",
      technology: "Python, FastAPI",
      responsibility: "Exposes application capabilities and processes requests.",
      createdAt: now,
      updatedAt: now,
    },
    {
      id: `${architectureId}-component-3`,
      architectureId,
      name: "Main Database",
      description: "Persistent application data storage.",
      type: "database",
      technology: "PostgreSQL",
      responsibility: "Stores users, projects, and application data.",
      createdAt: now,
      updatedAt: now,
    },
    {
      id: `${architectureId}-component-4`,
      architectureId,
      name: "Identity Provider",
      description: "External identity and access management.",
      type: "external_system",
      technology: "OIDC",
      responsibility: "Handles user authentication and identity federation.",
      createdAt: now,
      updatedAt: now,
    },
  ];
}

export function createMockRelationships(
  architectureId: string
): ArchitectureRelationship[] {
  const now = new Date().toISOString();

  return [
    {
      id: `${architectureId}-relationship-1`,
      architectureId,
      sourceComponentId: `${architectureId}-component-1`,
      targetComponentId: `${architectureId}-component-2`,
      type: "communicates-with",
      description: "The web application calls the backend API.",
      protocol: "HTTPS / REST",
      createdAt: now,
      updatedAt: now,
    },
    {
      id: `${architectureId}-relationship-2`,
      architectureId,
      sourceComponentId: `${architectureId}-component-2`,
      targetComponentId: `${architectureId}-component-3`,
      type: "communicates-with",
      description: "The backend API reads and writes application data.",
      protocol: "SQL",
      createdAt: now,
      updatedAt: now,
    },
    {
      id: `${architectureId}-relationship-3`,
      architectureId,
      sourceComponentId: `${architectureId}-component-1`,
      targetComponentId: `${architectureId}-component-4`,
      type: "communicates-with",
      description: "Users authenticate through the identity provider.",
      protocol: "OIDC",
      createdAt: now,
      updatedAt: now,
    },
  ];
}

