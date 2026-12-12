
import { useCallback, useEffect, useState } from "react";

import {
  createRequirement as createRequirementInStore,
  deleteRequirement as deleteRequirementInStore,
  getRequirements,
  updateRequirement as updateRequirementInStore,
} from "../data/requirement-store";

import type {
  CreateRequirementInput,
  Requirement,
  UpdateRequirementInput,
} from "../types/requirement";

export function useRequirements(projectId: string) {
  const [requirements, setRequirements] = useState<Requirement[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const refresh = useCallback(() => {
    if (!projectId) {
      setRequirements([]);
      setError(null);
      setIsLoading(false);
      return;
    }

    try {
      const data = getRequirements(projectId);
      setRequirements(data);
      setError(null);
    } catch {
      setError("Unable to load requirements.");
    } finally {
      setIsLoading(false);
    }
  }, [projectId]);

  useEffect(() => {
    setIsLoading(true);
    setRequirements([]);

    const handleRequirementsUpdated = () => {
      refresh();
    };

    window.addEventListener(
      "wasl:requirements-updated",
      handleRequirementsUpdated,
    );

    refresh();

    return () => {
      window.removeEventListener(
        "wasl:requirements-updated",
        handleRequirementsUpdated,
      );
    };
  }, [refresh]);

  const create = useCallback(
    (input: CreateRequirementInput) => {
      if (!projectId) {
        throw new Error("A project ID is required.");
      }

      return createRequirementInStore(projectId, input);
    },
    [projectId],
  );

  const update = useCallback(
    (requirementId: string, input: UpdateRequirementInput) => {
      if (!projectId) {
        throw new Error("A project ID is required.");
      }

      return updateRequirementInStore(projectId, requirementId, input);
    },
    [projectId],
  );

  const remove = useCallback(
    (requirementId: string) => {
      if (!projectId) {
        throw new Error("A project ID is required.");
      }

      return deleteRequirementInStore(projectId, requirementId);
    },
    [projectId],
  );

  return {
    requirements,
    isLoading,
    error,
    refresh,
    createRequirement: create,
    updateRequirement: update,
    deleteRequirement: remove,
  };
}

