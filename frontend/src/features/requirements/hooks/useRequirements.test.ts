
import { act, renderHook, waitFor } from "@testing-library/react";
import { beforeEach, describe, expect, it } from "vitest";

import { useRequirements } from "./useRequirements";

describe("useRequirements", () => {
  beforeEach(() => {
    localStorage.clear();
  });

  it("loads requirements for a project", async () => {
    const { result } = renderHook(() => useRequirements("project-1"));

    await waitFor(() => {
      expect(result.current.isLoading).toBe(false);
    });

    expect(result.current.error).toBeNull();
    expect(result.current.requirements).toHaveLength(3);
    expect(
      result.current.requirements.every(
        (requirement) => requirement.projectId === "project-1",
      ),
    ).toBe(true);
  });

  it("creates a requirement and refreshes the list", async () => {
    const { result } = renderHook(() => useRequirements("project-1"));

    await waitFor(() => {
      expect(result.current.requirements).toHaveLength(3);
    });

    act(() => {
      result.current.createRequirement({
        title: "User profile management",
        description: "Users can manage their profile information.",
        type: "functional",
        priority: "medium",
        rationale: "Support user self-service.",
        acceptanceCriteria: [
          "Users can update their profile.",
        ],
      });
    });

    await waitFor(() => {
      expect(result.current.requirements).toHaveLength(4);
    });

    expect(result.current.requirements[3].reference).toBe("REQ-004");
  });

  it("updates a requirement and refreshes the list", async () => {
    const { result } = renderHook(() => useRequirements("project-1"));

    await waitFor(() => {
      expect(result.current.requirements).toHaveLength(3);
    });

    const requirement = result.current.requirements[0];

    act(() => {
      result.current.updateRequirement(requirement.id, {
        title: "Updated authentication",
        description: "Updated description.",
        type: requirement.type,
        priority: requirement.priority,
        rationale: requirement.rationale,
        acceptanceCriteria: ["Updated acceptance criterion."],
      });
    });

    await waitFor(() => {
      expect(
        result.current.requirements.find(
          (item) => item.id === requirement.id,
        )?.title,
      ).toBe("Updated authentication");
    });
  });

  it("deletes a requirement and refreshes the list", async () => {
    const { result } = renderHook(() => useRequirements("project-1"));

    await waitFor(() => {
      expect(result.current.requirements).toHaveLength(3);
    });

    const requirementId = result.current.requirements[0].id;

    act(() => {
      result.current.deleteRequirement(requirementId);
    });

    await waitFor(() => {
      expect(result.current.requirements).toHaveLength(2);
    });

    expect(
      result.current.requirements.some(
        (item) => item.id === requirementId,
      ),
    ).toBe(false);
  });

  it("loads requirements when the project changes", async () => {
    const { result, rerender } = renderHook(
      ({ projectId }) => useRequirements(projectId),
      { initialProps: { projectId: "project-1" } },
    );

    await waitFor(() => {
      expect(result.current.requirements).toHaveLength(3);
    });

    rerender({ projectId: "project-2" });

    await waitFor(() => {
      expect(
        result.current.requirements.every(
          (item) => item.projectId === "project-2",
        ),
      ).toBe(true);
    });
  });
});

