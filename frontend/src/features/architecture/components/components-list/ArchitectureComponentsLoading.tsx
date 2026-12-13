
import { Skeleton } from "@/components/ui/skeleton";

export function ArchitectureComponentsLoading() {
  return (
    <div className="space-y-3" aria-label="Loading architecture components">
      <Skeleton className="h-10 w-full" />

      {Array.from({ length: 4 }).map((_, index) => (
        <Skeleton key={index} className="h-14 w-full" />
      ))}
    </div>
  );
}

