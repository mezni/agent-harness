
import {
  Activity,
  Bot,
  ChartNoAxesCombined,
  CircleDollarSign,
  GitBranch,
  LayoutDashboard,
  Plug,
  ShieldCheck,
  Workflow,
} from "lucide-react";

import { NavLink } from "react-router-dom";
import { cn } from "@/lib/utils";

const navigation = [
  {
    label: "Overview",
    items: [
      {
        title: "Dashboard",
        path: "/",
        icon: LayoutDashboard,
      },
    ],
  },
  {
    label: "Agent Platform",
    items: [
      {
        title: "Agents",
        path: "/agents",
        icon: Bot,
      },
      {
        title: "Workflows",
        path: "/workflows",
        icon: Workflow,
      },
      {
        title: "Executions",
        path: "/executions",
        icon: GitBranch,
      },
    ],
  },
  {
    label: "Platform Management",
    items: [
      {
        title: "Integrations",
        path: "/integrations",
        icon: Plug,
      },
      {
        title: "Governance",
        path: "/governance",
        icon: ShieldCheck,
      },
      {
        title: "Observability",
        path: "/observability",
        icon: Activity,
      },
      {
        title: "FinOps",
        path: "/finops",
        icon: CircleDollarSign,
      },
      {
        title: "Analytics",
        path: "/analytics",
        icon: ChartNoAxesCombined,
      },
    ],
  },
];

export function Sidebar() {
  return (
    <aside className="hidden w-64 shrink-0 border-r bg-white lg:flex lg:flex-col">
      <div className="flex h-16 items-center gap-3 border-b px-5">
        <div className="flex size-9 items-center justify-center rounded-lg bg-zinc-900 text-white">
          <Bot className="size-5" />
        </div>

        <div>
          <p className="text-sm font-semibold">Agent Harness</p>
          <p className="text-xs text-muted-foreground">
            Execution Platform
          </p>
        </div>
      </div>

      <nav className="flex-1 space-y-6 overflow-y-auto p-4">
        {navigation.map((group) => (
          <div key={group.label}>
            <p className="mb-2 px-3 text-xs font-semibold uppercase tracking-wider text-muted-foreground">
              {group.label}
            </p>

            <div className="space-y-1">
              {group.items.map((item) => {
                const Icon = item.icon;

                return (
                  <NavLink
                    key={item.path}
                    to={item.path}
                    end={item.path === "/"}
                    className={({ isActive }) =>
                      cn(
                        "flex items-center gap-3 rounded-md px-3 py-2 text-sm transition-colors",
                        isActive
                          ? "bg-zinc-100 font-medium text-zinc-950"
                          : "text-zinc-600 hover:bg-zinc-50 hover:text-zinc-950",
                      )
                    }
                  >
                    <Icon className="size-4" />
                    {item.title}
                  </NavLink>
                );
              })}
            </div>
          </div>
        ))}
      </nav>

      <div className="border-t p-4">
        <p className="text-xs text-muted-foreground">
          Agent Harness · Local Development
        </p>
      </div>
    </aside>
  );
}

