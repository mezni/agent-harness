
import {
  Blocks,
  Calculator,
  FileText,
  FolderKanban,
  LayoutDashboard,
  LockKeyhole,
  Settings,
  X,
} from "lucide-react";
import { NavLink } from "react-router";

type SidebarProps = {
  open: boolean;
  onClose: () => void;
};

const navigation = [
  {
    label: "Workspace",
    items: [
      { label: "Dashboard", path: "/dashboard", icon: LayoutDashboard },
    ],
  },
  {
    label: "Management",
    items: [
      { label: "Projects", path: "/projects", icon: FolderKanban },
    ],
  },
  {
    label: "Design",
    items: [
      { label: "Requirements", path: "/requirements", icon: FileText },
      { label: "Architecture", path: "/architecture", icon: Blocks },
    ],
  },
  {
    label: "Assessment",
    items: [
      { label: "Security", path: "/security", icon: LockKeyhole },
      { label: "Costing", path: "/costing", icon: Calculator },
    ],
  },
  {
    label: "Deliverables",
    items: [
      { label: "Documents", path: "/documents", icon: FileText },
    ],
  },
];

export default function Sidebar({ open, onClose }: SidebarProps) {
  return (
    <>
      {open && (
        <button
          aria-label="Close navigation"
          className="fixed inset-0 z-40 bg-black/40 lg:hidden"
          onClick={onClose}
        />
      )}

      <aside
        className={`fixed inset-y-0 left-0 z-50 flex w-64 flex-col
          bg-[#17243A] text-white transition-transform duration-200
          lg:translate-x-0
          ${open ? "translate-x-0" : "-translate-x-full"}`}
      >
        <div className="flex h-16 items-center justify-between border-b border-white/10 px-6">
          <span className="text-xl font-bold tracking-wide">wasl</span>

          <button
            onClick={onClose}
            className="rounded-md p-2 text-slate-300 hover:bg-white/10 lg:hidden"
            aria-label="Close sidebar"
          >
            <X size={20} />
          </button>
        </div>

        <nav className="flex-1 space-y-7 overflow-y-auto px-3 py-6">
          {navigation.map((group) => (
            <div key={group.label}>
              <p className="mb-2 px-3 text-xs font-semibold uppercase tracking-wider text-slate-400">
                {group.label}
              </p>

              <div className="space-y-1">
                {group.items.map((item) => {
                  const Icon = item.icon;

                  return (
                    <NavLink
                      key={item.path}
                      to={item.path}
                      onClick={onClose}
                      className={({ isActive }) =>
                        `flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm transition-colors ${
                          isActive
                            ? "bg-[#2457D6] font-medium text-white"
                            : "text-slate-300 hover:bg-white/10 hover:text-white"
                        }`
                      }
                    >
                      <Icon size={18} />
                      <span>{item.label}</span>
                    </NavLink>
                  );
                })}
              </div>
            </div>
          ))}
        </nav>

        <div className="border-t border-white/10 p-3">
          <NavLink
            to="/settings"
            onClick={onClose}
            className={({ isActive }) =>
              `flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm ${
                isActive
                  ? "bg-[#2457D6] text-white"
                  : "text-slate-300 hover:bg-white/10 hover:text-white"
              }`
            }
          >
            <Settings size={18} />
            Settings
          </NavLink>
        </div>

        <div className="border-t border-white/10 p-4">
          <div className="flex items-center gap-3">
            <div className="flex h-9 w-9 items-center justify-center rounded-full bg-blue-500 text-sm font-semibold">
              WA
            </div>
            <div>
              <p className="text-sm font-medium">Workspace Admin</p>
              <p className="text-xs text-slate-400">Administrator</p>
            </div>
          </div>
        </div>
      </aside>
    </>
  );
}

