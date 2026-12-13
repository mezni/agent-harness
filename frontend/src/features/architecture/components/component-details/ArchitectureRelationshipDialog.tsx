import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";

import { ArchitectureRelationshipForm } from "../relationship-form";

import type {
  ArchitectureComponent,
  ArchitectureRelationship,
  CreateArchitectureRelationshipInput,
} from "../../types/architecture";

interface Props {
  open: boolean;
  onOpenChange: (open: boolean) => void;
  componentId: string;
  components: ArchitectureComponent[];
  relationship?: ArchitectureRelationship | null;
  onSubmit: (input: CreateArchitectureRelationshipInput) => void;
}

export function ArchitectureRelationshipDialog({
  open,
  onOpenChange,
  componentId,
  components,
  relationship,
  onSubmit,
}: Props) {
  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="max-h-[90vh] overflow-y-auto sm:max-w-xl">
        <DialogHeader>
          <DialogTitle>
            {relationship ? "Edit relationship" : "Add relationship"}
          </DialogTitle>
          <DialogDescription>
            {relationship
              ? "Update how this component relates to another component."
              : "Connect this component to another component in the architecture."}
          </DialogDescription>
        </DialogHeader>

        {open && (
          <ArchitectureRelationshipForm
            key={relationship?.id ?? "new"}
            currentComponentId={componentId}
            availableComponents={components}
            initialRelationship={relationship}
            onSubmit={onSubmit}
            onCancel={() => onOpenChange(false)}
          />
        )}
      </DialogContent>
    </Dialog>
  );
}
