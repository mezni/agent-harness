
import { useCallback, useEffect, useState } from "react";

import {
  getArchitectureOverview,
  initializeArchitecture,
  subscribeToArchitectureUpdates,
} from "../data/architecture-store";

import type { ArchitectureOverview } from "../types/architecture";

interface UseArchitectureResult {
  data: ArchitectureOverview | null;
  isLoading: boolean;
  error: string | null;
  refresh: () => void;
}

export function useArchitecture(
  projectId: string
): UseArchitectureResult {
  const [data, setData] = useState<ArchitectureOverview | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const refresh = useCallback(() => {
    if (!projectId) {
      setData(null);
      setError("A project ID is required.");
      setIsLoading(false);
      return;
    }

    try {
      setError(null);
      setIsLoading(true);

      initializeArchitecture(projectId);

      const overview = getArchitectureOverview(projectId);

      setData(overview);
    } catch (err) {
      setData(null);
      setError(
        err instanceof Error
          ? err.message
          : "Unable to load architecture."
      );
    } finally {
      setIsLoading(false);
    }
  }, [projectId]);

  useEffect(() => {
    refresh();

    const unsubscribe = subscribeToArchitectureUpdates(refresh);

    return unsubscribe;
  }, [refresh]);

  return {
    data,
    isLoading,
    error,
    refresh,
  };
}

