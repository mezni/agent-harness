import { useMemo, useState } from "react";

import { Button } from "@/components/ui/button";
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";
import { Input } from "@/components/ui/input";
import { Textarea } from "@/components/ui/textarea";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";

import type {
  ArchitectureComponent,
  ArchitectureRelationship,
  CreateArchitectureRelationshipInput,
} from "../../types/architecture";

const relationshipTypeOptions: Array<{
  value: ArchitectureRelationship["type"];
  label: string;
}> = [
  { value: "dependency", label: "Dependency" },
  { value: "synchronous", label: "Synchronous" },
  { value: "asynchronous", label: "Asynchronous" },
  { value: "data_flow", label: "Data flow" },
];

interface FormProps {
  componentId: string;
  components: ArchitectureComponent[];
  relationship?: ArchitectureRelationship | null;
  onSubmit: (input: CreateArchitectureRelationshipInput) => void;
  onCancel: () => void;
}

function ArchitectureRelationshipForm({
  componentId,
  components,
  relationship,
  onSubmit,
  onCancel,
}: FormProps) {
  const currentIsSource = relationship
    ? relationship.sourceComponentId === componentId
    : true;

  const [otherComponentId, setOtherComponentId] = useState(() =>
    relationship
      ? currentIsSource
        ? relationship.targetComponentId
        : relationship.sourceComponentId
      : ""
  );
  const [type, setType] = useState<ArchitectureRelationship["type"]>(
    relationship?.type ?? "dependency"
  );
  const [description, setDescription] = useState(
    relationship?.description ?? ""
  );
  const [protocol, setProtocol] = useState(relationship?.protocol ?? "");
  const [error, setError] = useState<string | null>(null);

  const otherComponents = useMemo(
    () => components.filter((component) => component.id !== componentId),
    [components, componentId]
  );

  const handleSubmit = (event: React.FormEvent<HTMLFormElement>) => {
    event.preventDefault();

    if (!otherComponentId) {
      setError("Select a component to relate to.");
      return;
    }

    onSubmit({
      sourceComponentId: currentIsSource
        ? componentId
        : otherComponentId,
      targetComponentId: currentIsSource
        ? otherComponentId
        : componentId,
      type,
      description: description.trim(),
      protocol: protocol.trim() || undefined,
    });
  };

  return (
    <form onSubmit={handleSubmit} className="space-y-5">
      <div className="space-y-2">
        <label
          htmlFor="relationship-component"
          className="text-sm font-medium"
        >
          Related component *
        </label>
        <Select
          value={otherComponentId}
          onValueChange={(value) => {
            setOtherComponentId(value ?? "");
            setError(null);
          }}
        >
          <SelectTrigger id="relationship-component">
            <SelectValue placeholder="Select a component" />
          </SelectTrigger>
          <SelectContent>
            {otherComponents.map((component) => (
              <SelectItem key={component.id} value={component.id}>
                {component.name}
              </SelectItem>
            ))}
          </SelectContent>
        </Select>
      </div>

      <div className="space-y-2">
        <label
          htmlFor="relationship-type"
          className="text-sm font-medium"
        >
          Relationship type *
        </label>
        <Select
          value={type}
          onValueChange={(value) =>
            setType(
              (value as ArchitectureRelationship["type"]) ?? "dependency"
            )
          }
        >
          <SelectTrigger id="relationship-type">
            <SelectValue placeholder="Select a relationship type" />
          </SelectTrigger>
          <SelectContent>
            {relationshipTypeOptions.map((option) => (
              <SelectItem key={option.value} value={option.value}>
                {option.label}
              </SelectItem>
            ))}
          </SelectContent>
        </Select>
      </div>

      <div className="space-y-2">
        <label
          htmlFor="relationship-protocol"
          className="text-sm font-medium"
        >
          Protocol
        </label>
        <Input
          id="relationship-protocol"
          value={protocol}
          onChange={(event) => setProtocol(event.target.value)}
          placeholder="e.g. REST, gRPC, AMQP"
        />
      </div>

      <div className="space-y-2">
        <label
          htmlFor="relationship-description"
          className="text-sm font-medium"
        >
          Description
        </label>
        <Textarea
          id="relationship-description"
          value={description}
          onChange={(event) => setDescription(event.target.value)}
          placeholder="Describe the interaction between these components..."
        />
      </div>

      {error && (
        <p className="text-sm text-destructive" role="alert">
          {error}
        </p>
      )}

      <DialogFooter>
        <Button type="button" variant="outline" onClick={onCancel}>
          Cancel
        </Button>
        <Button type="submit">
          {relationship ? "Save changes" : "Add relationship"}
        </Button>
      </DialogFooter>
    </form>
  );
}

interface Props {
  open: boolean;
  onOpenChange: (open: boolean) => void;
  componentId: string;
  components: ArchitectureComponent[];
  relationship?: ArchitectureRelationship | null;
  onSubmit: (input: CreateArchitectureRelationshipInput) => void;
}

export function ArchitectureRelationshipDialog({
  open,
  onOpenChange,
  componentId,
  components,
  relationship,
  onSubmit,
}: Props) {
  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="max-h-[90vh] overflow-y-auto sm:max-w-xl">
        <DialogHeader>
          <DialogTitle>
            {relationship ? "Edit relationship" : "Add relationship"}
          </DialogTitle>
          <DialogDescription>
            {relationship
              ? "Update how this component relates to another component."
              : "Connect this component to another component in the architecture."}
          </DialogDescription>
        </DialogHeader>

        {open && (
          <ArchitectureRelationshipForm
            key={relationship?.id ?? "new"}
            componentId={componentId}
            components={components}
            relationship={relationship}
            onSubmit={onSubmit}
            onCancel={() => onOpenChange(false)}
          />
        )}
      </DialogContent>
    </Dialog>
  );
}
