import { useState, type FormEvent } from "react";

import { Button } from "@/components/ui/button";
import { Textarea } from "@/components/ui/textarea";

import { relationshipTypeLabels } from "../component-details/relationship-utils";

import type {
  ArchitectureRelationship,
  ArchitectureRelationshipType,
  CreateArchitectureRelationshipInput,
} from "../../types/architecture";

const relationshipTypeOptions: ArchitectureRelationshipType[] = [
  "depends-on",
  "communicates-with",
  "contains",
  "integrates-with",
];

interface Props {
  currentComponentId: string;
  availableComponents: Array<{
    id: string;
    name: string;
  }>;
  initialRelationship?: ArchitectureRelationship | null;
  onSubmit: (relationship: CreateArchitectureRelationshipInput) => void;
  onCancel: () => void;
}

export function ArchitectureRelationshipForm({
  currentComponentId,
  availableComponents,
  initialRelationship,
  onSubmit,
  onCancel,
}: Props) {
  const currentIsSource = initialRelationship
    ? initialRelationship.sourceComponentId === currentComponentId
    : true;

  const initialOtherComponentId = initialRelationship
    ? currentIsSource
      ? initialRelationship.targetComponentId
      : initialRelationship.sourceComponentId
    : "";

  const [otherComponentId, setOtherComponentId] = useState(
    initialOtherComponentId
  );
  const [type, setType] = useState<ArchitectureRelationshipType>(
    initialRelationship?.type ?? "depends-on"
  );
  const [description, setDescription] = useState(
    initialRelationship?.description ?? ""
  );

  const candidates = availableComponents.filter(
    (component) => component.id !== currentComponentId
  );

  function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();

    if (!otherComponentId) return;

    onSubmit({
      sourceComponentId: currentIsSource
        ? currentComponentId
        : otherComponentId,
      targetComponentId: currentIsSource
        ? otherComponentId
        : currentComponentId,
      type,
      description: description.trim(),
      protocol: initialRelationship?.protocol,
    });
  }

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      <div className="space-y-2">
        <label htmlFor="relationship-target" className="text-sm font-medium">
          Related component *
        </label>

        <select
          id="relationship-target"
          className="h-8 w-full rounded-lg border border-input bg-transparent px-2.5 text-sm outline-none focus-visible:border-ring focus-visible:ring-3 focus-visible:ring-ring/50"
          value={otherComponentId}
          onChange={(event) => setOtherComponentId(event.target.value)}
          required
        >
          <option value="">Select a component</option>

          {candidates.map((component) => (
            <option key={component.id} value={component.id}>
              {component.name}
            </option>
          ))}
        </select>
      </div>

      <div className="space-y-2">
        <label htmlFor="relationship-type" className="text-sm font-medium">
          Relationship type *
        </label>

        <select
          id="relationship-type"
          className="h-8 w-full rounded-lg border border-input bg-transparent px-2.5 text-sm outline-none focus-visible:border-ring focus-visible:ring-3 focus-visible:ring-ring/50"
          value={type}
          onChange={(event) =>
            setType(event.target.value as ArchitectureRelationshipType)
          }
        >
          {relationshipTypeOptions.map((value) => (
            <option key={value} value={value}>
              {relationshipTypeLabels[value]}
            </option>
          ))}
        </select>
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
          rows={3}
          value={description}
          onChange={(event) => setDescription(event.target.value)}
          placeholder="Describe how the components interact..."
        />
      </div>

      <div className="flex justify-end gap-2">
        <Button type="button" variant="outline" onClick={onCancel}>
          Cancel
        </Button>

        <Button type="submit" disabled={!otherComponentId}>
          {initialRelationship ? "Save changes" : "Add relationship"}
        </Button>
      </div>
    </form>
  );
}
