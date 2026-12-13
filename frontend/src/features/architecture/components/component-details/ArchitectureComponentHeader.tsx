import { ArrowLeft, Pencil, Trash2 } from "lucide-react";
import { Button } from "@/components/ui/button";
import type { ArchitectureComponent } from "../../types/architecture";

interface Props {
  component: ArchitectureComponent;
  onBack: () => void;
  onEdit: () => void;
  onDelete: () => void;
}

export function ArchitectureComponentHeader({
  component,
  onBack,
  onEdit,
  onDelete,
}: Props) {
  return (
    <div className="space-y-4">
      <Button variant="ghost" onClick={onBack}>
        <ArrowLeft className="mr-2 h-4 w-4" />
        Back to components
      </Button>

      <div className="flex flex-col justify-between gap-4 sm:flex-row sm:items-center">
        <div>
          <h1 className="text-2xl font-semibold">{component.name}</h1>
          <p className="text-sm text-muted-foreground">
            {component.type} · {component.technology}
          </p>
        </div>

        <div className="flex gap-2">
          <Button variant="outline" onClick={onEdit}>
            <Pencil className="mr-2 h-4 w-4" />
            Edit
          </Button>

          <Button variant="destructive" onClick={onDelete}>
            <Trash2 className="mr-2 h-4 w-4" />
            Delete
          </Button>
        </div>
      </div>
    </div>
  );
}
