
import type { Requirement } from "../types/requirement";

export function createMockRequirements(
  projectId: string,
): Requirement[] {
  const now = new Date().toISOString();

  return [
    {
      id: `${projectId}-req-001`,
      projectId,
      reference: "REQ-001",
      title: "User authentication",
      description:
        "The system must allow users to securely authenticate using their registered credentials.",
      type: "functional",
      priority: "critical",
      status: "draft",
      rationale:
        "Authentication protects access to project resources.",
      acceptanceCriteria: [
        "Users can sign in with valid credentials.",
        "Invalid credentials are rejected.",
        "Users can securely sign out.",
      ],
      createdAt: now,
      updatedAt: now,
    },
    {
      id: `${projectId}-req-002`,
      projectId,
      reference: "REQ-002",
      title: "System availability",
      description:
        "The system should provide high availability during business operating hours.",
      type: "non_functional",
      priority: "high",
      status: "approved",
      rationale:
        "Availability is important for business continuity.",
      acceptanceCriteria: [
        "The target monthly availability is at least 99.9%.",
        "Service interruptions must be monitored.",
      ],
      createdAt: now,
      updatedAt: now,
    },
    {
      id: `${projectId}-req-003`,
      projectId,
      reference: "REQ-003",
      title: "Business approval workflow",
      description:
        "Business stakeholders must be able to review and approve requirements.",
      type: "business",
      priority: "medium",
      status: "draft",
      rationale:
        "Formal approval provides traceability for design decisions.",
      acceptanceCriteria: [
        "Stakeholders can review submitted requirements.",
        "Approval decisions are recorded.",
      ],
      createdAt: now,
      updatedAt: now,
    },
  ];
}

