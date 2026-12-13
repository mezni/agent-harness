import { useMemo, useState } from "react";
import { useNavigate, useParams } from "react-router";
import { toast } from "sonner";

import { ArchitectureComponentDetails } from "../components/component-details";
import { ArchitectureRelationshipDialog } from "../components/component-details/ArchitectureRelationshipDialog";
import { ArchitectureRelationshipDeleteDialog } from "../components/component-details/ArchitectureRelationshipDeleteDialog";
import { ArchitectureComponentEditDialog } from "../components/component-form/ArchitectureComponentEditDialog";
import { ArchitectureComponentDeleteDialog } from "../components/component-form/ArchitectureComponentDeleteDialog";
import { useArchitectureComponents } from "../hooks/useArchitectureComponents";
import type {
  ArchitectureComponent,
  ArchitectureRelationship,
  CreateArchitectureRelationshipInput,
} from "../types/architecture";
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
    createRelationship,
    updateRelationship,
    deleteRelationship,
  } = useArchitectureComponents(projectId ?? "");

  const [isEditOpen, setIsEditOpen] = useState(false);
  const [isDeleteOpen, setIsDeleteOpen] = useState(false);
  const [isDeleting, setIsDeleting] = useState(false);
  const [isRelationshipOpen, setIsRelationshipOpen] = useState(false);
  const [editingRelationship, setEditingRelationship] =
    useState<ArchitectureRelationship | null>(null);
  const [deletingRelationship, setDeletingRelationship] =
    useState<ArchitectureRelationship | null>(null);
  const [isDeletingRelationship, setIsDeletingRelationship] =
    useState(false);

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
    navigate(`/projects/${projectId}/architecture/components`);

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

  const handleRelationshipSubmit = (
    input: CreateArchitectureRelationshipInput
  ) => {
    try {
      if (editingRelationship) {
        updateRelationship(editingRelationship.id, input);
        toast.success("Relationship updated.");
      } else {
        createRelationship(input);
        toast.success("Relationship added.");
      }

      setIsRelationshipOpen(false);
      setEditingRelationship(null);
    } catch {
      toast.error(
        "Unable to save relationship. Please check the details and try again."
      );
    }
  };

  const handleDeleteRelationship = (id: string) => {
    setIsDeletingRelationship(true);

    try {
      const deleted = deleteRelationship(id);

      if (!deleted) {
        toast.error("Unable to delete relationship. Please try again.");
        return;
      }

      toast.success("Relationship deleted.");
      setDeletingRelationship(null);
    } catch {
      toast.error("Unable to delete relationship. Please try again.");
    } finally {
      setIsDeletingRelationship(false);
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
        onAddRelationship={() => {
          setEditingRelationship(null);
          setIsRelationshipOpen(true);
        }}
        onEditRelationship={(relationship) => {
          setEditingRelationship(relationship);
          setIsRelationshipOpen(true);
        }}
        onDeleteRelationship={(relationship) => {
          setDeletingRelationship(relationship);
        }}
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

      <ArchitectureRelationshipDialog
        open={isRelationshipOpen}
        onOpenChange={(open) => {
          setIsRelationshipOpen(open);
          if (!open) setEditingRelationship(null);
        }}
        componentId={component.id}
        components={components}
        relationship={editingRelationship}
        onSubmit={handleRelationshipSubmit}
      />

      <ArchitectureRelationshipDeleteDialog
        relationship={deletingRelationship}
        open={Boolean(deletingRelationship)}
        isDeleting={isDeletingRelationship}
        onOpenChange={(open) => {
          if (!open && isDeletingRelationship) return;
          if (!open) setDeletingRelationship(null);
        }}
        onConfirm={handleDeleteRelationship}
      />
    </>
  );
}
