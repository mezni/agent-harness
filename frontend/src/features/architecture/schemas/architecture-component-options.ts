export const ARCHITECTURE_COMPONENT_TYPES = [
  { value: "user_interface", label: "Frontend" },
  { value: "api", label: "API" },
  { value: "service", label: "Service" },
  { value: "database", label: "Database" },
  { value: "message_broker", label: "Integration" },
  { value: "external_system", label: "External System" },
  { value: "infrastructure", label: "Infrastructure" },
] as const;
