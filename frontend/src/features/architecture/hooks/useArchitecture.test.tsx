
import { beforeEach, describe, expect, it } from "vitest";
import { act, renderHook, waitFor } from "@testing-library/react";

import { useArchitecture } from "./useArchitecture";
import { getArchitectureOverview } from "../data/architecture-store";

describe("useArchitecture", () => {
  beforeEach(() => {
    localStorage.clear();
  });

  it("loads the architecture for a project", async () => {
    const { result } = renderHook(() => useArchitecture("project-1"));

    await waitFor(() => {
      expect(result.current.isLoading).toBe(false);
    });

    expect(result.current.error).toBeNull();
    expect(result.current.data?.architecture.projectId).toBe("project-1");
    expect(result.current.data?.components).toHaveLength(4);
    expect(result.current.data?.relationships).toHaveLength(3);
  });

  it("isolates architecture data by project", async () => {
    const first = renderHook(() => useArchitecture("project-1"));
    const second = renderHook(() => useArchitecture("project-2"));

    await waitFor(() => {
      expect(first.result.current.isLoading).toBe(false);
      expect(second.result.current.isLoading).toBe(false);
    });

    expect(first.result.current.data?.architecture.id).not.toBe(
      second.result.current.data?.architecture.id
    );

    expect(first.result.current.data?.components[0].architectureId).toBe(
      first.result.current.data?.architecture.id
    );
  });

  it("refreshes when the architecture store changes", async () => {
    const { result } = renderHook(() => useArchitecture("project-1"));

    await waitFor(() => {
      expect(result.current.data).not.toBeNull();
    });

    act(() => {
      result.current.refresh();
    });

    await waitFor(() => {
      expect(result.current.isLoading).toBe(false);
    });

    expect(result.current.data).toEqual(
      getArchitectureOverview("project-1")
    );
  });

  it("reports an error when the project ID is missing", async () => {
    const { result } = renderHook(() => useArchitecture(""));

    await waitFor(() => {
      expect(result.current.isLoading).toBe(false);
    });

    expect(result.current.data).toBeNull();
    expect(result.current.error).toBe("A project ID is required.");
  });
});

