import { useMemo, useState } from "react";
import { useNavigate, useParams } from "react-router";
import { toast } from "sonner";

import { ArchitectureComponentDetails } from "../components/component-details";
import { ArchitectureComponentEditDialog } from "../components/component-form/ArchitectureComponentEditDialog";
import { ArchitectureComponentDeleteDialog } from "../components/component-form/ArchitectureComponentDeleteDialog";
import { useArchitectureComponents } from "../hooks/useArchitectureComponents";
import type { ArchitectureComponent } from "../types/architecture";
import type { ArchitectureComponentFormValues } from "../schemas/architecture-component.schema";

export default function ArchitectureComponentDetailsPage() {
  const { projectId, componentId } = useParams<{
    projectId: string;
    componentId: string;
  }>();
  const navigate = useNavigate();

  const {
    components,
    relationships,
    isLoading,
    updateComponent,
    deleteComponent,
  } = useArchitectureComponents(projectId ?? "");

  const [isEditOpen, setIsEditOpen] = useState(false);
  const [isDeleteOpen, setIsDeleteOpen] = useState(false);
  const [isDeleting, setIsDeleting] = useState(false);

  const component = components.find((item) => item.id === componentId);

  const componentNames = useMemo(
    () =>
      components.reduce<Record<string, string>>((names, item) => {
        names[item.id] = item.name;
        return names;
      }, {}),
    [components]
  );

  const backToComponents = () =>
    navigate(`/projects/${projectId}/architecture`);

  const handleUpdateComponent = (
    id: string,
    values: ArchitectureComponentFormValues
  ) => {
    try {
      updateComponent(id, {
        name: values.name,
        type: values.type as ArchitectureComponent["type"],
        technology: values.technology,
        responsibility: values.responsibility,
        description: values.description ?? "",
      });

      toast.success("Component updated.");
      setIsEditOpen(false);
    } catch {
      toast.error("Unable to update component. Please try again.");
    }
  };

  const handleDeleteComponent = (id: string) => {
    setIsDeleting(true);

    try {
      const deleted = deleteComponent(id);

      if (!deleted) {
        toast.error("Unable to delete component. Please try again.");
        return;
      }

      toast.success("Component deleted.");
      setIsDeleteOpen(false);
      backToComponents();
    } catch {
      toast.error("Unable to delete component. Please try again.");
    } finally {
      setIsDeleting(false);
    }
  };

  if (isLoading) {
    return (
      <div className="space-y-4 p-6">
        <div className="h-8 w-64 animate-pulse rounded bg-muted" />
        <div className="h-40 animate-pulse rounded bg-muted" />
      </div>
    );
  }

  if (!component) {
    return (
      <div className="space-y-4 p-6">
        <h1 className="text-xl font-semibold">Component not found</h1>
        <p className="text-muted-foreground">
          The requested architecture component does not exist.
        </p>
        <button onClick={backToComponents}>Back to components</button>
      </div>
    );
  }

  return (
    <>
      <ArchitectureComponentDetails
        component={component}
        relationships={relationships}
        componentNames={componentNames}
        onBack={backToComponents}
        onEdit={() => setIsEditOpen(true)}
        onDelete={() => setIsDeleteOpen(true)}
      />

      <ArchitectureComponentEditDialog
        component={component}
        open={isEditOpen}
        onOpenChange={setIsEditOpen}
        onSubmit={handleUpdateComponent}
      />

      <ArchitectureComponentDeleteDialog
        component={component}
        open={isDeleteOpen}
        isDeleting={isDeleting}
        onOpenChange={(open) => {
          if (!open && isDeleting) return;
          setIsDeleteOpen(open);
        }}
        onConfirm={handleDeleteComponent}
      />
    </>
  );
}
