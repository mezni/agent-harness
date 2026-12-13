
import { useCallback, useEffect, useState } from "react";

import {
  createArchitectureComponent,
  createArchitectureRelationship,
  deleteArchitectureComponent,
  deleteArchitectureRelationship,
  getArchitectureOverview,
  initializeArchitecture,
  subscribeToArchitectureUpdates,
  updateArchitectureComponent,
  updateArchitectureRelationship,
} from "../data/architecture-store";

import type {
  ArchitectureComponent,
  ArchitectureRelationship,
  CreateArchitectureComponentInput,
  CreateArchitectureRelationshipInput,
  UpdateArchitectureComponentInput,
} from "../types/architecture";

interface UseArchitectureComponentsResult {
  components: ArchitectureComponent[];
  relationships: ArchitectureRelationship[];
  isLoading: boolean;
  error: string | null;
  refresh: () => void;
  createComponent: (
    input: CreateArchitectureComponentInput
  ) => ArchitectureComponent;
  updateComponent: (
    componentId: string,
    input: UpdateArchitectureComponentInput
  ) => ArchitectureComponent;
  deleteComponent: (componentId: string) => boolean;
  createRelationship: (
    input: CreateArchitectureRelationshipInput
  ) => ArchitectureRelationship;
  updateRelationship: (
    relationshipId: string,
    input: CreateArchitectureRelationshipInput
  ) => ArchitectureRelationship;
  deleteRelationship: (relationshipId: string) => boolean;
}

export function useArchitectureComponents(
  projectId: string
): UseArchitectureComponentsResult {
  const [components, setComponents] = useState<ArchitectureComponent[]>([]);
  const [relationships, setRelationships] = useState<
    ArchitectureRelationship[]
  >([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const refresh = useCallback(() => {
    if (!projectId) {
      setComponents([]);
      setRelationships([]);
      setError("A project ID is required.");
      setIsLoading(false);
      return;
    }

    try {
      setError(null);
      setIsLoading(true);

      initializeArchitecture(projectId);

      const overview = getArchitectureOverview(projectId);
      setComponents(overview.components);
      setRelationships(overview.relationships);
    } catch (err) {
      setComponents([]);
      setRelationships([]);
      setError(
        err instanceof Error
          ? err.message
          : "Unable to load architecture components."
      );
    } finally {
      setIsLoading(false);
    }
  }, [projectId]);

  useEffect(() => {
    refresh();

    return subscribeToArchitectureUpdates(refresh);
  }, [refresh]);

  const createComponent = useCallback(
    (input: CreateArchitectureComponentInput) => {
      try {
        const component = createArchitectureComponent(projectId, input);
        setError(null);
        return component;
      } catch (err) {
        const message =
          err instanceof Error
            ? err.message
            : "Unable to create component.";

        setError(message);
        throw err;
      }
    },
    [projectId]
  );

  const updateComponent = useCallback(
    (componentId: string, input: UpdateArchitectureComponentInput) => {
      try {
        const component = updateArchitectureComponent(
          projectId,
          componentId,
          input
        );

        setError(null);
        return component;
      } catch (err) {
        const message =
          err instanceof Error
            ? err.message
            : "Unable to update component.";

        setError(message);
        throw err;
      }
    },
    [projectId]
  );

  const deleteComponent = useCallback(
    (componentId: string) => {
      try {
        const deleted = deleteArchitectureComponent(
          projectId,
          componentId
        );

        setError(null);
        return deleted;
      } catch (err) {
        const message =
          err instanceof Error
            ? err.message
            : "Unable to delete component.";

        setError(message);
        throw err;
      }
    },
    [projectId]
  );

  const createRelationship = useCallback(
    (input: CreateArchitectureRelationshipInput) => {
      try {
        const relationship = createArchitectureRelationship(
          projectId,
          input
        );

        setError(null);
        return relationship;
      } catch (err) {
        setError(
          err instanceof Error
            ? err.message
            : "Unable to create relationship."
        );

        throw err;
      }
    },
    [projectId]
  );

  const updateRelationship = useCallback(
    (
      relationshipId: string,
      input: CreateArchitectureRelationshipInput
    ) => {
      try {
        const relationship = updateArchitectureRelationship(
          projectId,
          relationshipId,
          input
        );

        setError(null);
        return relationship;
      } catch (err) {
        setError(
          err instanceof Error
            ? err.message
            : "Unable to update relationship."
        );

        throw err;
      }
    },
    [projectId]
  );

  const deleteRelationship = useCallback(
    (relationshipId: string) => {
      try {
        const deleted = deleteArchitectureRelationship(
          projectId,
          relationshipId
        );

        setError(null);
        return deleted;
      } catch (err) {
        setError(
          err instanceof Error
            ? err.message
            : "Unable to delete relationship."
        );

        throw err;
      }
    },
    [projectId]
  );

  return {
    components,
    relationships,
    isLoading,
    error,
    refresh,
    createComponent,
    updateComponent,
    deleteComponent,
    createRelationship,
    updateRelationship,
    deleteRelationship,
  };
}

