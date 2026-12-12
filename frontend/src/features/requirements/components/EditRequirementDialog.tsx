
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";

import { RequirementForm } from "./RequirementForm";
import type {
  Requirement,
  UpdateRequirementInput,
} from "../types/requirement";

interface EditRequirementDialogProps {
  requirement: Requirement | null;
  open: boolean;
  onOpenChange: (open: boolean) => void;
  onSubmit: (
    requirementId: string,
    input: UpdateRequirementInput,
  ) => void;
}

export function EditRequirementDialog({
  requirement,
  open,
  onOpenChange,
  onSubmit,
}: EditRequirementDialogProps) {
  if (!requirement) {
    return null;
  }

  const requirementId = requirement.id;

  function handleSubmit(input: UpdateRequirementInput) {
    onSubmit(requirementId, input);
  }

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="max-h-[90vh] overflow-y-auto sm:max-w-2xl">
        <DialogHeader>
          <DialogTitle>Edit {requirement.reference}</DialogTitle>
          <DialogDescription>
            Update the requirement details. Editing an approved requirement
            will return it to Draft for review.
          </DialogDescription>
        </DialogHeader>

        <RequirementForm
          key={requirement.id}
          initialValues={requirement}
          submitLabel="Save changes"
          onSubmit={handleSubmit}
          onCancel={() => onOpenChange(false)}
        />
      </DialogContent>
    </Dialog>
  );
}

