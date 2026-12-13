import { z } from "zod";

export const architectureComponentSchema = z.object({
  id: z.string(),
  architectureId: z.string(),
  name: z.string().min(1, "Name is required"),
  description: z.string().optional(),
  type: z.enum([
    "user_interface",
    "api",
    "service",
    "database",
    "message_broker",
    "external_system",
    "infrastructure",
  ]),
  technology: z.string().min(1, "Technology is required"),
  responsibility: z.string().min(1, "Responsibility is required"),
  createdAt: z.string().optional(),
  updatedAt: z.string().optional(),
});

export type ArchitectureComponentFormValues = z.infer<typeof architectureComponentSchema>;