import { Button } from "@/components/ui/button";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import { Eye, Pencil, Trash2 } from "lucide-react";
import { useNavigate } from "react-router";

import type { ArchitectureComponent } from "../../types/architecture";

interface ArchitectureComponentsTableProps {
  components: ArchitectureComponent[];
  onView: (component: ArchitectureComponent) => void;
  onEdit: (component: ArchitectureComponent) => void;
  onDelete: (component: ArchitectureComponent) => void;
}

export function ArchitectureComponentsTable({
  components,
  onView,
  onEdit,
  onDelete,
}: ArchitectureComponentsTableProps) {
  const navigate = useNavigate();

  return (
    <div className="overflow-hidden rounded-lg border">
      <Table>
        <TableHeader>
          <TableRow>
            <TableHead>Name</TableHead>
            <TableHead>Type</TableHead>
            <TableHead>Technology</TableHead>
            <TableHead>Responsibility</TableHead>
            <TableHead className="text-right">Actions</TableHead>
          </TableRow>
        </TableHeader>

        <TableBody>
          {components.map((component) => (
            <TableRow key={component.id}>
              <TableCell>
                <Button
                  variant="link"
                  onClick={() =>
                    navigate(`components/${component.id}`)
                  }
                >
                  {component.name}
                </Button>
              </TableCell>

              <TableCell>{component.type}</TableCell>

              <TableCell>{component.technology}</TableCell>

              <TableCell className="max-w-xs truncate">
                {component.responsibility}
              </TableCell>

              <TableCell>
                <div className="flex justify-end gap-1">
                  <Button
                    variant="ghost"
                    size="icon"
                    aria-label={`View ${component.name}`}
                    onClick={() => onView(component)}
                  >
                    <Eye className="h-4 w-4" />
                  </Button>

                  <Button
                    variant="ghost"
                    size="icon"
                    aria-label={`Edit ${component.name}`}
                    onClick={() => onEdit(component)}
                  >
                    <Pencil className="h-4 w-4" />
                  </Button>

                  <Button
                    variant="ghost"
                    size="icon"
                    aria-label={`Delete ${component.name}`}
                    onClick={() => onDelete(component)}
                  >
                    <Trash2 className="h-4 w-4" />
                  </Button>
                </div>
              </TableCell>
            </TableRow>
          ))}
        </TableBody>
      </Table>
    </div>
  );
}