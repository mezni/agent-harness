
import {
  Bell,
  ChevronDown,
  Search,
} from "lucide-react";

import { Avatar, AvatarFallback } from "@/components/ui/avatar";
import { Button } from "@/components/ui/button";

export function Header() {
  return (
    <header className="flex h-16 items-center justify-between border-b bg-white px-6">
      <div className="flex items-center gap-3">
        <div className="relative hidden md:block">
          <Search className="absolute left-3 top-1/2 size-4 -translate-y-1/2 text-muted-foreground" />

          <input
            type="search"
            placeholder="Search platform..."
            aria-label="Search platform"
            className="h-9 w-64 rounded-md border bg-zinc-50 pl-9 pr-3 text-sm outline-none focus:border-zinc-400"
          />
        </div>
      </div>

      <div className="flex items-center gap-3">
        <Button
          variant="ghost"
          size="icon"
          aria-label="Notifications"
        >
          <Bell className="size-4" />
        </Button>

        <div className="flex items-center gap-2 border-l pl-3">
          <Avatar className="size-8">
            <AvatarFallback>AD</AvatarFallback>
          </Avatar>

          <div className="hidden text-left sm:block">
            <p className="text-sm font-medium">Administrator</p>
            <p className="text-xs text-muted-foreground">
              Local environment
            </p>
          </div>

          <ChevronDown className="size-4 text-muted-foreground" />
        </div>
      </div>
    </header>
  );
}

