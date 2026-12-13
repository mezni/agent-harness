
export function ArchitectureComponentsTable() {
  return (
    <div className="rounded-lg border">
      <div className="grid grid-cols-4 gap-4 border-b bg-muted/50 px-4 py-3 text-sm font-medium">
        <span>Name</span>
        <span>Type</span>
        <span>Technology</span>
        <span>Responsibility</span>
      </div>

      <div className="px-4 py-12 text-center text-sm text-muted-foreground">
        Components will appear here.
      </div>
    </div>
  );
}

