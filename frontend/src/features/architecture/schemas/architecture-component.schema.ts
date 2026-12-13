
import { z } from "zod";

export const architectureComponentSchema = z.object({
  name: z
    .string()
    .trim()
    .min(1, "Component name is required")
    .max(100, "Component name must not exceed 100 characters"),

  type: z
    .string()
    .min(1, "Component type is required"),

  technology: z
    .string()
    .trim()
    .min(1, "Technology is required")
    .max(100, "Technology must not exceed 100 characters"),

  responsibility: z
    .string()
    .trim()
    .min(1, "Responsibility is required")
    .max(500, "Responsibility must not exceed 500 characters"),

  description: z
    .string()
    .trim()
    .max(1000, "Description must not exceed 1000 characters")
    .optional()
    .or(z.literal("")),
});

export type ArchitectureComponentFormValues = z.infer<
  typeof architectureComponentSchema
>;

