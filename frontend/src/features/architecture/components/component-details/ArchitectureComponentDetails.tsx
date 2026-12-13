import type { ArchitectureComponent } from "../../types/architecture";
import { ArchitectureComponentHeader } from "./ArchitectureComponentHeader";
import { ArchitectureComponentInformation } from "./ArchitectureComponentInformation";

interface Props {
  component: ArchitectureComponent;
  onBack: () => void;
  onEdit: () => void;
  onDelete: () => void;
}

export function ArchitectureComponentDetails({
  component,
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
    </div>
  );
}
