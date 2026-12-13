
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";

import {
  ArchitectureComponentForm,
} from "./ArchitectureComponentForm";

import type {
  ArchitectureComponentFormValues,
} from "../../schemas/architecture-component.schema";

interface Props {
  open: boolean;
  onOpenChange: (open: boolean) => void;
  onSubmit: (values: ArchitectureComponentFormValues) => void;
}

export function ArchitectureComponentCreateDialog({
  open,
  onOpenChange,
  onSubmit,
}: Props) {
  const handleSubmit = (values: ArchitectureComponentFormValues) => {
    onSubmit(values);
  };

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="max-h-[90vh] overflow-y-auto sm:max-w-xl">
        <DialogHeader>
          <DialogTitle>Add Architecture Component</DialogTitle>
          <DialogDescription>
            Define a new component in your solution architecture.
          </DialogDescription>
        </DialogHeader>

        <ArchitectureComponentForm
          mode="create"
          onSubmit={handleSubmit}
          onCancel={() => onOpenChange(false)}
        />
      </DialogContent>
    </Dialog>
  );
}

