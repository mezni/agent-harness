
import type {
  Requirement,
  CreateRequirementInput,
  UpdateRequirementInput,
} from "../types/requirement";

import { createMockRequirements } from "./mock-requirements";

const STORAGE_KEY = "wasl.requirements";
const INITIALIZED_KEY = "wasl.requirements.initialized";

function readAllRequirements(): Requirement[] {
  try {
    const stored = localStorage.getItem(STORAGE_KEY);

    if (!stored) return [];

    const parsed: unknown = JSON.parse(stored);

    return Array.isArray(parsed) ? parsed as Requirement[] : [];
  } catch {
    return [];
  }
}

function saveAllRequirements(requirements: Requirement[]): void {
  localStorage.setItem(STORAGE_KEY, JSON.stringify(requirements));
}

function getInitializedProjects(): string[] {
  try {
    const stored = localStorage.getItem(INITIALIZED_KEY);

    if (!stored) return [];

    const parsed: unknown = JSON.parse(stored);

    return Array.isArray(parsed) &&
      parsed.every((item) => typeof item === "string")
      ? parsed
      : [];
  } catch {
    return [];
  }
}

function markProjectInitialized(projectId: string): void {
  const initialized = getInitializedProjects();

  if (!initialized.includes(projectId)) {
    localStorage.setItem(
      INITIALIZED_KEY,
      JSON.stringify([...initialized, projectId]),
    );
  }
}

function notifyRequirementsUpdated(): void {
  window.dispatchEvent(new Event("wasl:requirements-updated"));
}

function generateReference(requirements: Requirement[]): string {
  const highestNumber = requirements.reduce((highest, requirement) => {
    const match = requirement.reference.match(/^REQ-(\d+)$/);

    return match
      ? Math.max(highest, Number(match[1]))
      : highest;
  }, 0);

  return `REQ-${String(highestNumber + 1).padStart(3, "0")}`;
}

function initializeProject(projectId: string): Requirement[] {
  const requirements = readAllRequirements();
  const initialized = getInitializedProjects();

  if (initialized.includes(projectId)) {
    return requirements.filter(
      (requirement) => requirement.projectId === projectId,
    );
  }

  const existingProjectRequirements = requirements.filter(
    (requirement) => requirement.projectId === projectId,
  );

  const seededRequirements = existingProjectRequirements.length > 0
    ? existingProjectRequirements
    : createMockRequirements(projectId);

  const otherProjectRequirements = requirements.filter(
    (requirement) => requirement.projectId !== projectId,
  );

  saveAllRequirements([
    ...otherProjectRequirements,
    ...seededRequirements,
  ]);

  markProjectInitialized(projectId);

  return seededRequirements;
}

export function getRequirements(projectId: string): Requirement[] {
  if (!projectId) return [];

  return initializeProject(projectId).sort((a, b) =>
    a.reference.localeCompare(b.reference, undefined, {
      numeric: true,
    }),
  );
}

export function getRequirementById(
  projectId: string,
  requirementId: string,
): Requirement | null {
  return getRequirements(projectId).find(
    (requirement) => requirement.id === requirementId,
  ) ?? null;
}

export function createRequirement(
  projectId: string,
  input: CreateRequirementInput,
): Requirement {
  // Initialize the project before reading all stored requirements.
  getRequirements(projectId);

  const requirements = readAllRequirements();

  const projectRequirements = getRequirements(projectId);

  const now = new Date().toISOString();

  const requirement: Requirement = {
    id: crypto.randomUUID(),
    projectId,
    reference: generateReference(projectRequirements),
    title: input.title.trim(),
    description: input.description.trim(),
    type: input.type,
    priority: input.priority,
    status: "draft",
    rationale: input.rationale?.trim() || undefined,
    acceptanceCriteria: input.acceptanceCriteria
      .map((criterion) => criterion.trim())
      .filter(Boolean),
    createdAt: now,
    updatedAt: now,
  };

  saveAllRequirements([...requirements, requirement]);
  notifyRequirementsUpdated();

  return requirement;
}

export function updateRequirement(
  projectId: string,
  requirementId: string,
  input: UpdateRequirementInput,
): Requirement | null {
  const requirements = readAllRequirements();

  const index = requirements.findIndex(
    (requirement) =>
      requirement.id === requirementId &&
      requirement.projectId === projectId,
  );

  if (index === -1) return null;

  const existing = requirements[index];

  const updatedRequirement: Requirement = {
    ...existing,
    title: input.title.trim(),
    description: input.description.trim(),
    type: input.type,
    priority: input.priority,
    rationale: input.rationale?.trim() || undefined,
    acceptanceCriteria: input.acceptanceCriteria
      .map((criterion) => criterion.trim())
      .filter(Boolean),
    status:
      existing.status === "approved" ? "draft" : existing.status,
    updatedAt: new Date().toISOString(),
  };

  const updatedRequirements = [...requirements];
  updatedRequirements[index] = updatedRequirement;

  saveAllRequirements(updatedRequirements);
  notifyRequirementsUpdated();

  return updatedRequirement;
}

export function deleteRequirement(
  projectId: string,
  requirementId: string,
): boolean {
  const requirements = readAllRequirements();

  const exists = requirements.some(
    (requirement) =>
      requirement.id === requirementId &&
      requirement.projectId === projectId,
  );

  if (!exists) return false;

  const updatedRequirements = requirements.filter(
    (requirement) =>
      !(
        requirement.id === requirementId &&
        requirement.projectId === projectId
      ),
  );

  saveAllRequirements(updatedRequirements);
  notifyRequirementsUpdated();

  return true;
}

