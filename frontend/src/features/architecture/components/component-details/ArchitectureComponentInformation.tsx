import type { ArchitectureComponent } from "../../types/architecture";

interface Props {
  component: ArchitectureComponent;
}

export function ArchitectureComponentInformation({
  component,
}: Props) {
  const fields = [
    { label: "Name", value: component.name },
    { label: "Type", value: component.type },
    { label: "Technology", value: component.technology },
    { label: "Responsibility", value: component.responsibility },
    {
      label: "Description",
      value: component.description || "No description provided.",
    },
    {
      label: "Created at",
      value: new Date(component.createdAt).toLocaleString(),
    },
    {
      label: "Updated at",
      value: new Date(component.updatedAt).toLocaleString(),
    },
  ];

  return (
    <section className="rounded-lg border bg-card p-6">
      <h2 className="mb-6 text-lg font-semibold">
        Component information
      </h2>

      <dl className="grid gap-6 sm:grid-cols-2">
        {fields.map((field) => (
          <div key={field.label} className="space-y-1">
            <dt className="text-sm text-muted-foreground">
              {field.label}
            </dt>
            <dd className="text-sm font-medium">
              {field.value}
            </dd>
          </div>
        ))}
      </dl>
    </section>
  );
}
