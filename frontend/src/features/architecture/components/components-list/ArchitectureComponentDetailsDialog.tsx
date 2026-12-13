
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";

import type { ArchitectureComponent } from "../../types/architecture";

interface Props {
  component: ArchitectureComponent | null;
  open: boolean;
  onOpenChange: (open: boolean) => void;
}

export function ArchitectureComponentDetailsDialog({
  component,
  open,
  onOpenChange,
}: Props) {
  if (!component) return null;

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent>
        <DialogHeader>
          <DialogTitle>{component.name}</DialogTitle>
          <DialogDescription>
            Architecture component details
          </DialogDescription>
        </DialogHeader>

        <div className="space-y-4">
          <div>
            <p className="text-sm font-medium">Type</p>
            <p className="text-sm text-muted-foreground">
              {component.type}
            </p>
          </div>

          <div>
            <p className="text-sm font-medium">Technology</p>
            <p className="text-sm text-muted-foreground">
              {component.technology}
            </p>
          </div>

          <div>
            <p className="text-sm font-medium">Responsibility</p>
            <p className="text-sm text-muted-foreground">
              {component.responsibility}
            </p>
          </div>
        </div>
      </DialogContent>
    </Dialog>
  );
}

