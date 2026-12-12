
import { act, renderHook, waitFor } from "@testing-library/react";
import { beforeEach, describe, expect, it } from "vitest";

import { useArchitectureComponents } from "./useArchitectureComponents";

import type { CreateArchitectureComponentInput } from "../types/architecture";

const validInput: CreateArchitectureComponentInput = {
  name: "Notification Service",
  description: "Handles application notifications.",
  type: "service",
  technology: "Python",
  responsibility: "Sends notifications to users.",
};

describe("useArchitectureComponents", () => {
  beforeEach(() => {
    localStorage.clear();
  });

  it("loads components for a project", async () => {
    const { result } = renderHook(() =>
      useArchitectureComponents("project-1")
    );

    await waitFor(() => {
      expect(result.current.isLoading).toBe(false);
    });

    expect(result.current.error).toBeNull();
    expect(result.current.components).toHaveLength(4);
  });

  it("creates a component and refreshes the list", async () => {
    const { result } = renderHook(() =>
      useArchitectureComponents("project-1")
    );

    await waitFor(() => {
      expect(result.current.components).toHaveLength(4);
    });

    act(() => {
      result.current.createComponent(validInput);
    });

    await waitFor(() => {
      expect(result.current.components).toHaveLength(5);
    });

    expect(
      result.current.components.some(
        (component) => component.name === "Notification Service"
      )
    ).toBe(true);
  });

  it("updates a component and refreshes the list", async () => {
    const { result } = renderHook(() =>
      useArchitectureComponents("project-1")
    );

    await waitFor(() => {
      expect(result.current.components).toHaveLength(4);
    });

    const componentId = result.current.components[0].id;

    act(() => {
      result.current.updateComponent(componentId, {
        name: "Updated Web Application",
        description: "Updated frontend description.",
        type: "user_interface",
        technology: "React and TypeScript",
        responsibility: "Provides the updated customer experience.",
      });
    });

    await waitFor(() => {
      expect(result.current.components[0].name).toBe(
        "Updated Web Application"
      );
    });
  });

  it("deletes a component and refreshes the list", async () => {
    const { result } = renderHook(() =>
      useArchitectureComponents("project-1")
    );

    await waitFor(() => {
      expect(result.current.components).toHaveLength(4);
    });

    const componentId = result.current.components[0].id;

    act(() => {
      result.current.deleteComponent(componentId);
    });

    await waitFor(() => {
      expect(result.current.components).toHaveLength(3);
    });

    expect(
      result.current.components.some(
        (component) => component.id === componentId
      )
    ).toBe(false);
  });

  it("rejects an invalid component and exposes the error", async () => {
    const { result } = renderHook(() =>
      useArchitectureComponents("project-1")
    );

    await waitFor(() => {
      expect(result.current.components).toHaveLength(4);
    });

    act(() => {
      expect(() =>
        result.current.createComponent({
          ...validInput,
          name: "AB",
        })
      ).toThrow(/name must be between/i);
    });

    expect(result.current.error).toMatch(/name must be between/i);
    expect(result.current.components).toHaveLength(4);
  });

  it("returns an empty list when project ID is missing", async () => {
    const { result } = renderHook(() =>
      useArchitectureComponents("")
    );

    await waitFor(() => {
      expect(result.current.isLoading).toBe(false);
    });

    expect(result.current.components).toEqual([]);
    expect(result.current.error).toBe("A project ID is required.");
  });
});

