
interface ArchitectureComponentsTableProps {
  components: any[];
  isLoading: boolean;
  error: string | null;
}

export function ArchitectureComponentsTable({
  components,
  isLoading,
  error,
}: ArchitectureComponentsTableProps) {
  if (isLoading) {
    return (
      <div className="rounded-lg border">
        <div className="grid grid-cols-4 gap-4 border-b bg-muted/50 px-4 py-3 text-sm font-medium">
          <span>Name</span>
          <span>Type</span>
          <span>Technology</span>
          <span>Responsibility</span>
        </div>

        <div className="px-4 py-12 text-center text-sm text-muted-foreground">
          Loading components...
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="rounded-lg border bg-red-50 border-red-200 p-4">
        <p className="text-sm text-red-800">Unable to load components</p>
        <p className="mt-1 text-sm text-red-700">{error}</p>
      </div>
    );
  }

  if (components.length === 0) {
    return (
      <div className="rounded-lg border">
        <div className="grid grid-cols-4 gap-4 border-b bg-muted/50 px-4 py-3 text-sm font-medium">
          <span>Name</span>
          <span>Type</span>
          <span>Technology</span>
          <span>Responsibility</span>
        </div>

        <div className="px-4 py-12 text-center text-sm text-muted-foreground">
          No components found
        </div>
      </div>
    );
  }

  return (
    <div className="rounded-lg border">
      <div className="grid grid-cols-4 gap-4 border-b bg-muted/50 px-4 py-3 text-sm font-medium">
        <span>Name</span>
        <span>Type</span>
        <span>Technology</span>
        <span>Responsibility</span>
      </div>

      <div className="px-4 py-12 overflow-x-auto text-sm text-muted-foreground">
        <table className="w-full">
          <thead>
            <tr>
              <th className="text-left">Name</th>
              <th className="text-left">Type</th>
              <th className="text-left">Technology</th>
              <th className="text-left">Responsibility</th>
            </tr>
          </thead>
          <tbody>
            {components.map((component) => (
              <tr key={component.id}>
                <td className="text-left">{component.name}</td>
                <td className="text-left">{component.type}</td>
                <td className="text-left">{component.technology}</td>
                <td className="text-left">{component.responsibility}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}

