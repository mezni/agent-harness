import { useState } from "react";
import { Plus, Trash2 } from "lucide-react";

import type {
  CreateRequirementInput,
  Requirement,
  RequirementPriority,
  RequirementType,
} from "../types/requirement";

interface RequirementFormProps {
  onSubmit: (input: CreateRequirementInput) => void;
  onCancel: () => void;
  initialValues?: Requirement;
  submitLabel?: string;
}

interface FormErrors {
  title?: string;
  description?: string;
  rationale?: string;
  acceptanceCriteria?: string;
}

export function RequirementForm({
  onSubmit,
  onCancel,
  initialValues,
  submitLabel = "Create requirement",
}: RequirementFormProps) {
  const [title, setTitle] = useState(initialValues?.title ?? "");
  const [description, setDescription] = useState(
    initialValues?.description ?? "",
  );
  const [type, setType] = useState<RequirementType>(
    initialValues?.type ?? "functional",
  );
  const [priority, setPriority] = useState<RequirementPriority>(
    initialValues?.priority ?? "medium",
  );
  const [rationale, setRationale] = useState(
    initialValues?.rationale ?? "",
  );
  const [criteria, setCriteria] = useState<string[]>(
    initialValues?.acceptanceCriteria.length
      ? [...initialValues.acceptanceCriteria]
      : [""],
  );
  const [errors, setErrors] = useState<FormErrors>({});
  const [isSubmitting, setIsSubmitting] = useState(false);

  function updateCriterion(index: number, value: string) {
    setCriteria((current) =>
      current.map((item, itemIndex) =>
        itemIndex === index ? value : item,
      ),
    );
  }

  function addCriterion() {
    setCriteria((current) => [...current, ""]);
  }

  function removeCriterion(index: number) {
    setCriteria((current) => current.filter((_, i) => i !== index));
  }

  function validate(): boolean {
    const nextErrors: FormErrors = {};

    if (title.trim().length < 3 || title.trim().length > 150) {
      nextErrors.title =
        "Title must contain between 3 and 150 characters.";
    }

    if (!description.trim() || description.trim().length > 2000) {
      nextErrors.description =
        "Description is required and must not exceed 2,000 characters.";
    }

    if (rationale.trim().length > 1000) {
      nextErrors.rationale =
        "Rationale must not exceed 1,000 characters.";
    }

    if (!criteria.some((item) => item.trim())) {
      nextErrors.acceptanceCriteria =
        "Add at least one acceptance criterion.";
    }

    setErrors(nextErrors);
    return Object.keys(nextErrors).length === 0;
  }

  function handleSubmit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();

    if (!validate()) {
      return;
    }

    setIsSubmitting(true);

    try {
      onSubmit({
        title: title.trim(),
        description: description.trim(),
        type,
        priority,
        rationale: rationale.trim() || undefined,
        acceptanceCriteria: criteria
          .map((item) => item.trim())
          .filter(Boolean),
      });
    } finally {
      setIsSubmitting(false);
    }
  }

  return (
    <form onSubmit={handleSubmit} className="space-y-5">
      <div className="space-y-2">
        <label htmlFor="requirement-title" className="text-sm font-medium">
          Title <span className="text-red-600">*</span>
        </label>
        <input
          id="requirement-title"
          value={title}
          onChange={(event) => setTitle(event.target.value)}
          maxLength={150}
          placeholder="e.g. User authentication"
          aria-invalid={Boolean(errors.title)}
          aria-describedby={errors.title ? "title-error" : undefined}
          className="h-10 w-full rounded-md border bg-background px-3 text-sm"
        />
        {errors.title && (
          <p id="title-error" className="text-sm text-red-600">
            {errors.title}
          </p>
        )}
      </div>

      <div className="space-y-2">
        <label
          htmlFor="requirement-description"
          className="text-sm font-medium"
        >
          Description <span className="text-red-600">*</span>
        </label>
        <textarea
          id="requirement-description"
          value={description}
          onChange={(event) => setDescription(event.target.value)}
          maxLength={2000}
          rows={4}
          placeholder="Describe what the system must do or achieve..."
          aria-invalid={Boolean(errors.description)}
          className="w-full rounded-md border bg-background px-3 py-2 text-sm"
        />
        {errors.description && (
          <p className="text-sm text-red-600">
            {errors.description}
          </p>
        )}
      </div>

      <div className="grid gap-4 sm:grid-cols-2">
        <div className="space-y-2">
          <label htmlFor="requirement-type" className="text-sm font-medium">
            Type
          </label>
          <select
            id="requirement-type"
            value={type}
            onChange={(event) =>
              setType(event.target.value as RequirementType)
            }
            className="h-10 w-full rounded-md border bg-background px-3 text-sm"
          >
            <option value="business">Business</option>
            <option value="functional">Functional</option>
            <option value="non_functional">Non-functional</option>
            <option value="constraint">Constraint</option>
          </select>
        </div>

        <div className="space-y-2">
          <label
            htmlFor="requirement-priority"
            className="text-sm font-medium"
          >
            Priority
          </label>
          <select
            id="requirement-priority"
            value={priority}
            onChange={(event) =>
              setPriority(event.target.value as RequirementPriority)
            }
            className="h-10 w-full rounded-md border bg-background px-3 text-sm"
          >
            <option value="critical">Critical</option>
            <option value="high">High</option>
            <option value="medium">Medium</option>
            <option value="low">Low</option>
          </select>
        </div>
      </div>

      <div className="space-y-2">
        <label htmlFor="requirement-rationale" className="text-sm font-medium">
          Business rationale
        </label>
        <textarea
          id="requirement-rationale"
          value={rationale}
          onChange={(event) => setRationale(event.target.value)}
          maxLength={1000}
          rows={3}
          placeholder="Why is this requirement important?"
          aria-invalid={Boolean(errors.rationale)}
          className="w-full rounded-md border bg-background px-3 py-2 text-sm"
        />
        {errors.rationale && (
          <p className="text-sm text-red-600">{errors.rationale}</p>
        )}
      </div>

      <div className="space-y-3">
        <div className="flex items-center justify-between">
          <label className="text-sm font-medium">
            Acceptance criteria <span className="text-red-600">*</span>
          </label>
          <button
            type="button"
            onClick={addCriterion}
            className="inline-flex items-center gap-1 text-sm font-medium text-primary"
          >
            <Plus className="h-4 w-4" />
            Add criterion
          </button>
        </div>

        {criteria.map((criterion, index) => (
          <div key={index} className="flex items-start gap-2">
            <textarea
              value={criterion}
              onChange={(event) =>
                updateCriterion(index, event.target.value)
              }
              rows={2}
              aria-label={`Acceptance criterion ${index + 1}`}
              placeholder={`Acceptance criterion ${index + 1}`}
              className="min-w-0 flex-1 rounded-md border bg-background px-3 py-2 text-sm"
            />
            <button
              type="button"
              onClick={() => removeCriterion(index)}
              disabled={criteria.length === 1}
              aria-label={`Remove acceptance criterion ${index + 1}`}
              className="rounded-md p-2 text-muted-foreground hover:bg-muted disabled:opacity-40"
            >
              <Trash2 className="h-4 w-4" />
            </button>
          </div>
        ))}

        {errors.acceptanceCriteria && (
          <p className="text-sm text-red-600">
            {errors.acceptanceCriteria}
          </p>
        )}
      </div>

      <div className="flex justify-end gap-3 border-t pt-4">
        <button
          type="button"
          onClick={onCancel}
          className="h-10 rounded-md border px-4 text-sm font-medium hover:bg-muted"
        >
          Cancel
        </button>

        <button
          type="submit"
          disabled={isSubmitting}
          className="h-10 rounded-md bg-primary px-4 text-sm font-medium text-primary-foreground hover:opacity-90 disabled:opacity-50"
        >
          {isSubmitting ? "Saving..." : submitLabel}
        </button>
      </div>
    </form>
  );
}
