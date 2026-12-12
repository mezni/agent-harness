
import {
  createMockArchitecture,
  createMockComponents,
  createMockRelationships,
} from "./mock-architecture";

import type {
  Architecture,
  ArchitectureComponent,
  ArchitectureOverview,
  ArchitectureRelationship,
  CreateArchitectureComponentInput,
  UpdateArchitectureComponentInput,
} from "../types/architecture";

const STORAGE_KEY = "wasl.architectures";
const INITIALIZED_KEY = "wasl.architectures.initialized";

const UPDATED_EVENT = "wasl:architectures-updated";

interface ArchitectureStore {
  architectures: Architecture[];
  components: ArchitectureComponent[];
  relationships: ArchitectureRelationship[];
}

function readStore(): ArchitectureStore {
  const raw = localStorage.getItem(STORAGE_KEY);

  if (!raw) {
    return {
      architectures: [],
      components: [],
      relationships: [],
    };
  }

  try {
    return JSON.parse(raw) as ArchitectureStore;
  } catch {
    return {
      architectures: [],
      components: [],
      relationships: [],
    };
  }
}

function saveStore(store: ArchitectureStore): void {
  localStorage.setItem(STORAGE_KEY, JSON.stringify(store));

  window.dispatchEvent(new Event(UPDATED_EVENT));
}

export function initializeArchitecture(
  projectId: string
): ArchitectureOverview {
  const initializedProjects = JSON.parse(
    localStorage.getItem(INITIALIZED_KEY) ?? "[]"
  ) as string[];

  const store = readStore();

  let architecture = store.architectures.find(
    (item) => item.projectId === projectId
  );

  if (!architecture && !initializedProjects.includes(projectId)) {
    architecture = createMockArchitecture(projectId);

    store.architectures.push(architecture);
    store.components.push(...createMockComponents(architecture.id));
    store.relationships.push(
      ...createMockRelationships(architecture.id)
    );

    initializedProjects.push(projectId);

    localStorage.setItem(
      INITIALIZED_KEY,
      JSON.stringify(initializedProjects)
    );

    saveStore(store);
  }

  return getArchitectureOverview(projectId);
}

export function getArchitectureOverview(
  projectId: string
): ArchitectureOverview {
  const store = readStore();

  const architecture = store.architectures.find(
    (item) => item.projectId === projectId
  );

  if (!architecture) {
    throw new Error(
      `Architecture not found for project: ${projectId}`
    );
  }

  return {
    architecture,
    components: store.components.filter(
      (item) => item.architectureId === architecture.id
    ),
    relationships: store.relationships.filter(
      (item) => item.architectureId === architecture.id
    ),
  };
}

export function subscribeToArchitectureUpdates(
  callback: () => void
): () => void {
  window.addEventListener(UPDATED_EVENT, callback);

  return () => {
    window.removeEventListener(UPDATED_EVENT, callback);
  };
}

function validateComponentInput(
  input: CreateArchitectureComponentInput
): void {
  const name = input.name.trim();
  const description = input.description.trim();
  const technology = input.technology.trim();
  const responsibility = input.responsibility.trim();

  if (name.length < 3 || name.length > 100) {
    throw new Error("Component name must be between 3 and 100 characters.");
  }

  if (!description || description.length > 1000) {
    throw new Error("Description is required and must not exceed 1000 characters.");
  }

  if (!technology || technology.length > 150) {
    throw new Error("Technology is required and must not exceed 150 characters.");
  }

  if (!responsibility || responsibility.length > 500) {
    throw new Error("Responsibility is required and must not exceed 500 characters.");
  }
}

function generateComponentId(): string {
  return globalThis.crypto?.randomUUID?.() ?? `component-${Date.now()}-${Math.random().toString(36).slice(2, 10)}`;
}

export function createArchitectureComponent(
  projectId: string,
  input: CreateArchitectureComponentInput
): ArchitectureComponent {
  const { architecture } = getArchitectureOverview(projectId);

  validateComponentInput(input);

  const now = new Date().toISOString();

  const component: ArchitectureComponent = {
    id: generateComponentId(),
    architectureId: architecture.id,
    name: input.name.trim(),
    description: input.description.trim(),
    type: input.type,
    technology: input.technology.trim(),
    responsibility: input.responsibility.trim(),
    createdAt: now,
    updatedAt: now,
  };

  const store = readStore();
  store.components.push(component);

  saveStore(store);

  return component;
}

export function updateArchitectureComponent(
  projectId: string,
  componentId: string,
  input: UpdateArchitectureComponentInput
): ArchitectureComponent {
  const { architecture } = getArchitectureOverview(projectId);

  validateComponentInput(input);

  const store = readStore();

  const index = store.components.findIndex(
    (component) =>
      component.id === componentId &&
      component.architectureId === architecture.id
  );

  if (index === -1) {
    throw new Error("Architecture component not found.");
  }

  const existing = store.components[index];

  const updated: ArchitectureComponent = {
    ...existing,
    name: input.name.trim(),
    description: input.description.trim(),
    type: input.type,
    technology: input.technology.trim(),
    responsibility: input.responsibility.trim(),
    updatedAt: new Date().toISOString(),
  };

  store.components[index] = updated;

  saveStore(store);

  return updated;
}

export function deleteArchitectureComponent(
  projectId: string,
  componentId: string
): boolean {
  const { architecture } = getArchitectureOverview(projectId);

  const store = readStore();

  const componentExists = store.components.some(
    (component) =>
      component.id === componentId &&
      component.architectureId === architecture.id
  );

  if (!componentExists) {
    return false;
  }

  store.components = store.components.filter(
    (component) =>
      !(
        component.id === componentId &&
        component.architectureId === architecture.id
      )
  );

  // Remove relationships that reference the deleted component.
  store.relationships = store.relationships.filter(
    (relationship) =>
      relationship.architectureId !== architecture.id ||
      (
        relationship.sourceComponentId !== componentId &&
        relationship.targetComponentId !== componentId
      )
  );

  saveStore(store);

  return true;
}

