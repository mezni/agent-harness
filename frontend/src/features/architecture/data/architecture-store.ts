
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

