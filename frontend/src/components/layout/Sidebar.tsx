import {
  Users,
  FileText,
  MessageSquare,
  Library,
  Download,
  ChartNoAxesCombined,
  Activity,
  X,
} from "lucide-react";

import { NavLink } from "react-router-dom";

import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";
import { useStatistics } from "@/hooks/useStatistics";

import { useAuth } from "@/auth/AuthContext";

const navigation = [
  { label: "User management", path: "/users", icon: Users },
  {
    label: "Research assistant",
    path: "/",
    icon: MessageSquare,
  },
  {
    label: "Article library",
    path: "/articles",
    icon: Library,
  },
  {
    label: "Ingestion dashboard",
    path: "/ingestion",
    icon: Download,
  },
  {
    label: "Retrieval evaluation",
    path: "/evaluation",
    icon: ChartNoAxesCombined,
  },
  {
    label: "System status",
    path: "/system",
    icon: Activity,
  },
];

interface SidebarProps {
  open: boolean;
  onClose: () => void;
}

export function Sidebar({
  open,
  onClose,
}: SidebarProps) {
  const { user } = useAuth();
  const {
    data: statistics,
    isPending,
    isError,
  } = useStatistics();

  const indexedArticles =
    statistics?.articles_by_status.indexed ?? 0;

  const registeredChunks =
    statistics?.registered_chunks ?? 0;

  return (
    <>
      {/* Mobile backdrop */}
      {open && (
        <button
          type="button"
          aria-label="Close navigation"
          className="fixed inset-0 z-40 bg-black/60 lg:hidden"
          onClick={onClose}
        />
      )}

      <aside
        className={cn(
          "fixed inset-y-0 left-0 z-50",
          "flex w-64 flex-col",
          "border-r border-sidebar-border",
          "bg-sidebar text-sidebar-foreground",
          "transition-transform duration-200",
          "lg:translate-x-0",
          open
            ? "translate-x-0"
            : "-translate-x-full",
        )}
      >
        {/* Branding */}
        <div className="border-b border-sidebar-border p-5">
          <div className="flex items-center gap-3">
            <div className="rounded-lg bg-primary p-2.5">
              <FileText className="size-6 text-primary-foreground" />
            </div>

            <h1 className="text-xl font-semibold tracking-tight text-foreground">
              DataDoc
            </h1>

            <Button
              variant="ghost"
              size="icon"
              className="ml-auto lg:hidden"
              onClick={onClose}
              aria-label="Close sidebar"
            >
              <X className="size-5" />
            </Button>
          </div>

          <p className="mt-3 text-xs text-muted-foreground">
            Scientific Research Assistant
          </p>
        </div>

        {/* Navigation */}
        <nav
          aria-label="Main navigation"
          className="flex-1 overflow-y-auto p-3"
        >
          <p className="mb-3 px-3 text-xs font-medium uppercase tracking-wider text-muted-foreground">
            Workspace
          </p>

          <div className="space-y-1">
            {navigation.filter(item => !["/ingestion", "/users"].includes(item.path) || user?.role === "admin").map((item) => {
              const Icon = item.icon;

              return (
                <NavLink
                  key={item.path}
                  to={item.path}
                  end={item.path === "/"}
                  onClick={onClose}
                  className={({ isActive }) =>
                    cn(
                      "flex items-center gap-3",
                      "rounded-lg px-3 py-3",
                      "text-sm font-medium",
                      "transition-colors",
                      isActive
                        ? "bg-sidebar-primary text-sidebar-primary-foreground"
                        : "hover:bg-sidebar-accent hover:text-sidebar-accent-foreground",
                    )
                  }
                >
                  <Icon className="size-4 shrink-0" />
                  <span>{item.label}</span>
                </NavLink>
              );
            })}
          </div>
        </nav>

        {/* Live knowledge pool statistics */}
        <div className="border-t border-sidebar-border p-5">
          <p className="mb-4 text-xs font-medium uppercase tracking-wider text-muted-foreground">
            Knowledge pool
          </p>

          <div
            className="grid grid-cols-2 gap-3"
            aria-live="polite"
          >
            <div>
              <p className="text-2xl font-semibold text-foreground">
                {statistics
                  ? indexedArticles.toLocaleString()
                  : "—"}
              </p>

              <p className="text-xs text-muted-foreground">
                Articles
              </p>
            </div>

            <div>
              <p className="text-2xl font-semibold text-foreground">
                {statistics
                  ? registeredChunks.toLocaleString()
                  : "—"}
              </p>

              <p className="text-xs text-muted-foreground">
                Chunks
              </p>
            </div>
          </div>

          {isPending && (
            <p className="mt-3 text-xs text-muted-foreground">
              Loading statistics...
            </p>
          )}

          {isError && (
            <p className="mt-3 text-xs text-warning">
              {statistics
                ? "Unable to refresh statistics."
                : "Statistics unavailable."}
            </p>
          )}

          {statistics && !isError && (
            <div className="mt-4 flex items-center gap-2">
              <span className="size-2 rounded-full bg-success" />

              <span className="text-xs text-muted-foreground">
                Statistics loaded
              </span>
            </div>
          )}
        </div>

        {/* Application version */}
        <div className="border-t border-sidebar-border px-5 py-4">
          <p className="text-xs text-muted-foreground">
            DataDoc v0.1.0
          </p>
        </div>
      </aside>
    </>
  );
}
