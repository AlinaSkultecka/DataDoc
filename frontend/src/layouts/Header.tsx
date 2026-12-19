import { useState } from "react";
import { Menu, ChevronRight } from "lucide-react";
import { useLocation } from "react-router-dom";

import { Button } from "@/components/ui/button";
import { useAuth } from "@/auth/AuthContext";
import { getErrorMessage } from "@/api/errors";


const pageTitles: Record<string, string> = {
  "/": "Research assistant",
  "/articles": "Article library",
  "/ingestion": "Ingestion dashboard",
  "/evaluation": "Retrieval evaluation",
  "/system": "System status",
  "/users": "User management",
};


interface HeaderProps {
  onMenuClick: () => void;
}


export function Header({
  onMenuClick,
}: HeaderProps) {

  const { user, signOut } = useAuth();
  const { pathname } = useLocation();

  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  const pageTitle =
    pageTitles[pathname] ?? "Page not found";


  // Sign out the current user.
  async function handleSignOut() {
    setBusy(true);
    setError("");

    try {
      await signOut();
    } catch (error) {
      setError(getErrorMessage(error));
    } finally {
      setBusy(false);
    }
  }


  return (
    <header className="app-header">

      {/* Mobile navigation button */}
      <Button
        variant="ghost"
        size="icon"
        className="lg:hidden"
        onClick={onMenuClick}
        aria-label="Open navigation"
      >
        <Menu className="size-5" />
      </Button>


      {/* Current page breadcrumb */}
      <div className="header-breadcrumb">

        <span className="header-workspace-label">
          Workspace
        </span>

        <ChevronRight className="header-chevron" />

        <span className="header-page-title">
          {pageTitle}
        </span>

      </div>


      {/* User account and sign-out controls */}
      <div className="header-account">

        {user && (
          <span className="header-user">
            {user.email} ({user.role})
          </span>
        )}

        {error && (
          <span
            role="alert"
            className="header-error"
          >
            {error}
          </span>
        )}

        <Button
          variant="outline"
          size="sm"
          disabled={busy}
          onClick={handleSignOut}
        >
          {busy ? "Signing out..." : "Sign out"}
        </Button>

      </div>

    </header>
  );
}