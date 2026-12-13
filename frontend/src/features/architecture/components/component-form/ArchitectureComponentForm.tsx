
import React, { useEffect, useState } from "react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Textarea } from "@/components/ui/textarea";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";

import {
  architectureComponentSchema,
  type ArchitectureComponentFormValues,
} from "../../schemas/architecture-component.schema";
import { ARCHITECTURE_COMPONENT_TYPES } from "../../schemas/architecture-component-options";

type FormErrors = Partial<
  Record<keyof ArchitectureComponentFormValues, string>
>;

interface ArchitectureComponentFormProps {
  mode: "create" | "edit";
  initialValues?: ArchitectureComponentFormValues;
  onSubmit: (values: ArchitectureComponentFormValues) => void;
  onCancel: () => void;
}

const defaultValues: ArchitectureComponentFormValues = {
  name: "",
  type: "",
  technology: "",
  responsibility: "",
  description: "",
};

export function ArchitectureComponentForm({
  mode,
  initialValues,
  onSubmit,
  onCancel,
}: ArchitectureComponentFormProps) {
  const [values, setValues] = useState<ArchitectureComponentFormValues>(
    initialValues ?? defaultValues
  );
  const [errors, setErrors] = useState<FormErrors>({});

  useEffect(() => {
    setValues(initialValues ?? defaultValues);
    setErrors({});
  }, [initialValues]);

  const validateForm = (): boolean => {
    const result = architectureComponentSchema.safeParse(values);

    if (result.success) {
      setErrors({});
      return true;
    }

    const nextErrors: FormErrors = {};

    result.error.issues.forEach((issue) => {
      const field = issue.path[0] as keyof ArchitectureComponentFormValues;

      if (!nextErrors[field]) {
        nextErrors[field] = issue.message;
      }
    });

    setErrors(nextErrors);
    return false;
  };

  const handleChange = (
    field: keyof ArchitectureComponentFormValues,
    value: string
  ) => {
    setValues((previous) => ({
      ...previous,
      [field]: value,
    }));

    setErrors((previous) => ({
      ...previous,
      [field]: undefined,
    }));
  };

  const handleSubmit = (event: React.FormEvent<HTMLFormElement>) => {
    event.preventDefault();

    if (!validateForm()) {
      return;
    }

    const result = architectureComponentSchema.safeParse(values);

    if (result.success) {
      onSubmit(result.data);
    }
  };

  return (
    <form onSubmit={handleSubmit} className="space-y-5">
      <div className="space-y-2">
        <label htmlFor="component-name" className="text-sm font-medium">
          Component name *
        </label>
        <Input
          id="component-name"
          value={values.name}
          onChange={(event) => handleChange("name", event.target.value)}
          placeholder="e.g. API Gateway"
          aria-invalid={Boolean(errors.name)}
        />
        {errors.name && (
          <p className="text-sm text-destructive" role="alert">
            {errors.name}
          </p>
        )}
      </div>

      <div className="space-y-2">
        <label htmlFor="component-type" className="text-sm font-medium">
          Component type *
        </label>
        <Select
          value={values.type}
          onValueChange={(value) => handleChange("type", value ?? "")}
        >
          <SelectTrigger
            id="component-type"
            aria-invalid={Boolean(errors.type)}
          >
            <SelectValue placeholder="Select component type" />
          </SelectTrigger>
          <SelectContent>
            {ARCHITECTURE_COMPONENT_TYPES.map((option) => (
              <SelectItem key={option.value} value={option.value}>
                {option.label}
              </SelectItem>
            ))}
          </SelectContent>
        </Select>
        {errors.type && (
          <p className="text-sm text-destructive" role="alert">
            {errors.type}
          </p>
        )}
      </div>

      <div className="space-y-2">
        <label htmlFor="component-technology" className="text-sm font-medium">
          Technology *
        </label>
        <Input
          id="component-technology"
          value={values.technology}
          onChange={(event) => handleChange("technology", event.target.value)}
          placeholder="e.g. FastAPI, PostgreSQL, React"
          aria-invalid={Boolean(errors.technology)}
        />
        {errors.technology && (
          <p className="text-sm text-destructive" role="alert">
            {errors.technology}
          </p>
        )}
      </div>

      <div className="space-y-2">
        <label htmlFor="component-responsibility" className="text-sm font-medium">
          Responsibility *
        </label>
        <Textarea
          id="component-responsibility"
          value={values.responsibility}
          onChange={(event) =>
            handleChange("responsibility", event.target.value)
          }
          placeholder="Describe what this component is responsible for..."
          aria-invalid={Boolean(errors.responsibility)}
        />
        {errors.responsibility && (
          <p className="text-sm text-destructive" role="alert">
            {errors.responsibility}
          </p>
        )}
      </div>

      <div className="space-y-2">
        <label htmlFor="component-description" className="text-sm font-medium">
          Description
        </label>
        <Textarea
          id="component-description"
          value={values.description ?? ""}
          onChange={(event) => handleChange("description", event.target.value)}
          placeholder="Additional details (optional)"
          aria-invalid={Boolean(errors.description)}
        />
        {errors.description && (
          <p className="text-sm text-destructive" role="alert">
            {errors.description}
          </p>
        )}
      </div>

      <div className="flex justify-end gap-3">
        <Button type="button" variant="outline" onClick={onCancel}>
          Cancel
        </Button>
        <Button type="submit">
          {mode === "create" ? "Create component" : "Save changes"}
        </Button>
      </div>
    </form>
  );
}

