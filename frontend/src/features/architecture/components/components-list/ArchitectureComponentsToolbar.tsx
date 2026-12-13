import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { Plus, Search, X } from "lucide-react";

interface ArchitectureComponentsToolbarProps {
  search: string;
  onSearchChange: (value: string) => void;
  type: string;
  onTypeChange: (value: string) => void;
  onReset: () => void;
}

export function ArchitectureComponentsToolbar({
  search,
  onSearchChange,
  type,
  onTypeChange,
  onReset,
}: ArchitectureComponentsToolbarProps) {
  return (
    <div className="flex flex-col gap-3 lg:flex-row lg:items-center lg:justify-between">
      <div className="flex flex-col gap-3 sm:flex-row">
        <div className="relative w-full sm:w-72">
          <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-muted-foreground" />

          <Input
            value={search}
            onChange={(event) => onSearchChange(event.target.value)}
            placeholder="Search name or technology..."
            className="pl-9"
          />
        </div>

        <Select
          value={type}
          onValueChange={(value) => onTypeChange(value ?? "all")}
        >
          <SelectTrigger className="w-full sm:w-48">
            <SelectValue placeholder="All component types" />
          </SelectTrigger>

          <SelectContent>
            <SelectItem value="all">All types</SelectItem>
            <SelectItem value="user_interface">Frontend</SelectItem>
            <SelectItem value="api">Backend</SelectItem>
            <SelectItem value="database">Database</SelectItem>
            <SelectItem value="message_broker">Integration</SelectItem>
            <SelectItem value="infrastructure">Infrastructure</SelectItem>
          </SelectContent>
        </Select>

        {(search || type !== "all") && (
          <Button variant="ghost" onClick={onReset}>
            <X className="mr-2 h-4 w-4" />
            Reset
          </Button>
        )}
      </div>

      <Button disabled>
        <Plus className="mr-2 h-4 w-4" />
        Add component
      </Button>
    </div>
  );
}