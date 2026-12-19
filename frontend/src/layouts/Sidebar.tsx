import {
  Users,
  FileText,
  MessageSquare,
  Library,
  Download,
  ChartNoAxesCombined,
  Activity,
  X,
  type LucideIcon,
} from "lucide-react";

import { NavLink } from "react-router-dom";

import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";
import { useStatistics } from "@/hooks/useStatistics";
import { useAuth } from "@/auth/AuthContext";


interface SidebarProps {
  open: boolean;
  onClose: () => void;
}


interface NavigationItem {
  label: string;
  path: string;
  icon: LucideIcon;
}


interface NavigationGroupProps {
  title: string;
  items: NavigationItem[];
  onClose: () => void;
}


// Navigation available to all authenticated users.
const workspaceNavigation: NavigationItem[] = [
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


// Navigation available only to administrators.
const adminNavigation: NavigationItem[] = [
  {
    label: "Ingestion dashboard",
    path: "/ingestion",
    icon: Download,
  },
  {
    label: "User management",
    path: "/users",
    icon: Users,
  },
];


// Reusable navigation group.
function NavigationGroup({
  title,
  items,
  onClose,
}: NavigationGroupProps) {
  return (
    <div className="sidebar-nav-group">

      <p className="sidebar-nav-heading">
        {title}
      </p>

      <div className="sidebar-nav-items">

        {items.map((item) => {
          const Icon = item.icon;

          return (
            <NavLink
              key={item.path}
              to={item.path}
              end={item.path === "/"}
              onClick={onClose}
              className={({ isActive }) =>
                cn(
                  "sidebar-nav-link",
                  isActive
                    ? "sidebar-nav-link-active"
                    : "sidebar-nav-link-inactive",
                )
              }
            >
              <Icon className="sidebar-nav-icon" />

              <span>{item.label}</span>
            </NavLink>
          );
        })}

      </div>

    </div>
  );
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


  const isAdmin = user?.role === "admin";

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
          className="sidebar-backdrop"
          onClick={onClose}
        />
      )}


      {/* Application sidebar */}
      <aside
        className={cn(
          "app-sidebar",
          open
            ? "sidebar-open"
            : "sidebar-closed",
        )}
      >

        {/* Application branding */}
        <div className="sidebar-brand">

          <div className="sidebar-brand-header">

            <div className="sidebar-logo">
              <FileText className="sidebar-logo-icon" />
            </div>

            <h1 className="sidebar-brand-title">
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

          <p className="sidebar-brand-description">
            Scientific Research Assistant
          </p>

        </div>


        {/* Application navigation */}
        <nav
          aria-label="Main navigation"
          className="sidebar-navigation"
        >

          <NavigationGroup
            title="Workspace"
            items={workspaceNavigation}
            onClose={onClose}
          />

          {isAdmin && (
            <NavigationGroup
              title="Administration"
              items={adminNavigation}
              onClose={onClose}
            />
          )}

        </nav>


        {/* Live knowledge pool statistics */}
        <div className="sidebar-knowledge">

          <p className="sidebar-section-heading">
            Knowledge pool
          </p>

          <div
            className="sidebar-statistics"
            aria-live="polite"
          >

            <div>
              <p className="sidebar-statistic-value">
                {statistics
                  ? indexedArticles.toLocaleString()
                  : "\u2014"}
              </p>

              <p className="helper-text">
                Articles
              </p>
            </div>

            <div>
              <p className="sidebar-statistic-value">
                {statistics
                  ? registeredChunks.toLocaleString()
                  : "\u2014"}
              </p>

              <p className="helper-text">
                Chunks
              </p>
            </div>

          </div>


          {/* Statistics loading state */}
          {isPending && (
            <p className="sidebar-statistics-message">
              Loading statistics...
            </p>
          )}


          {/* Statistics error state */}
          {isError && (
            <p className="sidebar-statistics-error">
              {statistics
                ? "Unable to refresh statistics."
                : "Statistics unavailable."}
            </p>
          )}


          {/* Statistics success state */}
          {statistics && !isError && (
            <div className="sidebar-statistics-status">

              <span className="status-dot status-dot-active" />

              <span className="helper-text">
                Statistics loaded
              </span>

            </div>
          )}

        </div>


        {/* Application version */}
        <div className="sidebar-footer">
          <p className="helper-text">
            DataDoc v0.1.0
          </p>
        </div>

      </aside>

    </>
  );
}
