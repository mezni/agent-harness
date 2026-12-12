
import { Badge } from "@/components/ui/badge";
import type { ArchitectureStatus } from "../types/architecture";

const statusConfig: Record<
  ArchitectureStatus,
  { label: string; className: string }
> = {
  draft: {
    label: "Draft",
    className: "bg-slate-100 text-slate-700",
  },
  in_review: {
    label: "In Review",
    className: "bg-amber-100 text-amber-800",
  },
  approved: {
    label: "Approved",
    className: "bg-green-100 text-green-800",
  },
};

interface Props {
  status: ArchitectureStatus;
}

export default function ArchitectureStatusBadge({ status }: Props) {
  const config = statusConfig[status];

  return (
    <Badge variant="outline" className={config.className}>
      {config.label}
    </Badge>
  );
}

