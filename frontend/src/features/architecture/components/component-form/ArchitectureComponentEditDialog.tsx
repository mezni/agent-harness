
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";

import { ArchitectureComponentForm } from "./ArchitectureComponentForm";

import type { ArchitectureComponent } from "../../types/architecture";
import type {
  ArchitectureComponentFormValues,
} from "../../schemas/architecture-component.schema";

interface Props {
  component: ArchitectureComponent | null;
  open: boolean;
  onOpenChange: (open: boolean) => void;
  onSubmit: (
    id: string,
    values: ArchitectureComponentFormValues
  ) => void;
}

export function ArchitectureComponentEditDialog({
  component,
  open,
  onOpenChange,
  onSubmit,
}: Props) {
  if (!component) return null;

  const initialValues: ArchitectureComponentFormValues = {
    name: component.name,
    type: component.type,
    technology: component.technology,
    responsibility: component.responsibility,
    description: component.description ?? "",
  };

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="max-h-[90vh] overflow-y-auto sm:max-w-xl">
        <DialogHeader>
          <DialogTitle>Edit Architecture Component</DialogTitle>
          <DialogDescription>
            Update the details of {component.name}.
          </DialogDescription>
        </DialogHeader>

        <ArchitectureComponentForm
          key={component.id}
          mode="edit"
          initialValues={initialValues}
          onSubmit={(values) => onSubmit(component.id, values)}
          onCancel={() => onOpenChange(false)}
        />
      </DialogContent>
    </Dialog>
  );
}

