import type {
  ArchitectureComponent,
  ArchitectureRelationship,
} from "../../types/architecture";
import { ArchitectureComponentHeader } from "./ArchitectureComponentHeader";
import { ArchitectureComponentInformation } from "./ArchitectureComponentInformation";
import { ArchitectureComponentRelationships } from "./ArchitectureComponentRelationships";

interface Props {
  component: ArchitectureComponent;
  relationships: ArchitectureRelationship[];
  componentNames: Record<string, string>;
  onBack: () => void;
  onEdit: () => void;
  onDelete: () => void;
}

export function ArchitectureComponentDetails({
  component,
  relationships,
  componentNames,
  onBack,
  onEdit,
  onDelete,
}: Props) {
  return (
    <div className="space-y-8">
      <ArchitectureComponentHeader
        component={component}
        onBack={onBack}
        onEdit={onEdit}
        onDelete={onDelete}
      />

      <ArchitectureComponentInformation component={component} />

      <ArchitectureComponentRelationships
        componentId={component.id}
        relationships={relationships}
        componentNames={componentNames}
      />
    </div>
  );
}
