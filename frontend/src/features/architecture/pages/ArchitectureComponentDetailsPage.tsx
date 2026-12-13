import { useNavigate, useParams } from "react-router";
import { ArchitectureComponentDetails } from "../components/component-details";
import { useArchitecture } from "../hooks/useArchitecture";

export function ArchitectureComponentDetailsPage() {
  const { componentId } = useParams<{ componentId: string }>();
  const navigate = useNavigate();

  const { components } = useArchitecture();

  const component = components.find(
    (item) => item.id === componentId
  );

  if (!component) {
    return (
      <div className="space-y-4 p-6">
        <h1 className="text-xl font-semibold">
          Component not found
        </h1>
        <p className="text-muted-foreground">
          The requested architecture component does not exist.
        </p>
        <button onClick={() => navigate("/architecture/components")}>
          Back to components
        </button>
      </div>
    );
  }

  return (
    <ArchitectureComponentDetails
      component={component}
      onBack={() => navigate("/architecture/components")}
      onEdit={() => {
        // Open the existing edit dialog.
      }}
      onDelete={() => {
        // Open the existing delete confirmation dialog.
      }}
    />
  );
}
