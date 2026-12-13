
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Plus, Search } from "lucide-react";

export function ArchitectureComponentsToolbar() {
  return (
    <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
      <div className="relative w-full sm:max-w-sm">
        <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-muted-foreground" />

        <Input
          placeholder="Search components..."
          className="pl-9"
          disabled
        />
      </div>

      <Button disabled>
        <Plus className="mr-2 h-4 w-4" />
        Add component
      </Button>
    </div>
  );
}

