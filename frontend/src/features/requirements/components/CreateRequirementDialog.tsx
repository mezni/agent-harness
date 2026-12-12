
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";

import { RequirementForm } from "./RequirementForm";
import type { CreateRequirementInput } from "../types/requirement";

interface CreateRequirementDialogProps {
  open: boolean;
  onOpenChange: (open: boolean) => void;
  onSubmit: (input: CreateRequirementInput) => void;
}

export function CreateRequirementDialog({
  open,
  onOpenChange,
  onSubmit,
}: CreateRequirementDialogProps) {
  function handleSubmit(input: CreateRequirementInput) {
    onSubmit(input);
  }

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="max-h-[90vh] overflow-y-auto sm:max-w-2xl">
        <DialogHeader>
          <DialogTitle>Create requirement</DialogTitle>
          <DialogDescription>
            Define a requirement and specify how its completion will be
            verified.
          </DialogDescription>
        </DialogHeader>

        <RequirementForm
          onSubmit={handleSubmit}
          onCancel={() => onOpenChange(false)}
        />
      </DialogContent>
    </Dialog>
  );
}

