
import { Layers, Plus, Search } from "lucide-react";
import { Button } from "@/components/ui/button";

interface Props {
  isFiltered: boolean;
  onAdd: () => void;
  onReset: () => void;
}

export function ArchitectureComponentsEmptyState({
  isFiltered,
  onAdd,
  onReset,
}: Props) {
  if (isFiltered) {
    return (
      <div className="flex flex-col items-center justify-center rounded-lg border border-dashed py-12 text-center">
        <Search className="mb-4 h-10 w-10 text-muted-foreground" />

        <h3 className="font-semibold">No components found</h3>

        <p className="mt-2 text-sm text-muted-foreground">
          Try changing your search or filters.
        </p>

        <Button variant="outline" className="mt-4" onClick={onReset}>
          Clear filters
        </Button>
      </div>
    );
  }

  return (
    <div className="flex flex-col items-center justify-center rounded-lg border border-dashed py-12 text-center">
      <Layers className="mb-4 h-10 w-10 text-muted-foreground" />

      <h3 className="font-semibold">No architecture components yet</h3>

      <p className="mt-2 text-sm text-muted-foreground">
        Start building your architecture by adding your first component.
      </p>

      <Button className="mt-4" onClick={onAdd}>
        <Plus className="mr-2 h-4 w-4" />
        Add component
      </Button>
    </div>
  );
}

