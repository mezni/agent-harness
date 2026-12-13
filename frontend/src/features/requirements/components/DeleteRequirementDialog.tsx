
import {
  AlertDialog,
  AlertDialogAction,
  AlertDialogCancel,
  AlertDialogContent,
  AlertDialogDescription,
  AlertDialogFooter,
  AlertDialogHeader,
  AlertDialogTitle,
} from "@/components/ui/alert-dialog";

import type { Requirement } from "../types/requirement";

interface DeleteRequirementDialogProps {
  requirement: Requirement | null;
  open: boolean;
  onOpenChange: (open: boolean) => void;
  onConfirm: (requirementId: string) => void;
}

export function DeleteRequirementDialog({
  requirement,
  open,
  onOpenChange,
  onConfirm,
}: DeleteRequirementDialogProps) {
  if (!requirement) {
    return null;
  }

  function handleConfirm() {
    onConfirm(requirement!.id);
  }

  return (
    <AlertDialog open={open} onOpenChange={onOpenChange}>
      <AlertDialogContent>
        <AlertDialogHeader>
          <AlertDialogTitle>
            Delete requirement?
          </AlertDialogTitle>

          <AlertDialogDescription>
            You are about to delete{" "}
            <strong>
              {requirement.reference} — {requirement.title}
            </strong>
            . This action cannot be undone.
          </AlertDialogDescription>
        </AlertDialogHeader>

        <AlertDialogFooter>
          <AlertDialogCancel>
            Cancel
          </AlertDialogCancel>

          <AlertDialogAction
            onClick={handleConfirm}
            className="bg-destructive text-destructive-foreground hover:bg-destructive/90"
          >
            Delete requirement
          </AlertDialogAction>
        </AlertDialogFooter>
      </AlertDialogContent>
    </AlertDialog>
  );
}

