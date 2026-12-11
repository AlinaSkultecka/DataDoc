import { Menu, ChevronRight } from "lucide-react";
import { useLocation } from "react-router-dom";

import { Button } from "@/components/ui/button";

import { useState } from "react";
import { useAuth } from "@/auth/AuthContext";
import { getErrorMessage } from "@/api/errors";

const pageTitles: Record<string, string> = {
  "/": "Research assistant",
  "/articles": "Article library",
  "/ingestion": "Ingestion dashboard",
  "/evaluation": "Retrieval evaluation",
  "/system": "System status",
};

interface HeaderProps {
  onMenuClick: () => void;
}

export function Header({
  onMenuClick,
}: HeaderProps) {
  const { user, signOut } = useAuth();
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  async function leave() {
    setBusy(true); setError("");
    try { await signOut(); } catch (e) { setError(getErrorMessage(e)); } finally { setBusy(false); }
  }
  const { pathname } = useLocation();

  const pageTitle =
    pageTitles[pathname] ?? "Page not found";

  return (
    <header className="sticky top-0 z-30 flex h-16 items-center gap-3 border-b bg-background px-4 md:px-6">
      <Button
        variant="ghost"
        size="icon"
        className="lg:hidden"
        onClick={onMenuClick}
        aria-label="Open navigation"
      >
        <Menu className="size-5" />
      </Button>

      <div className="flex items-center gap-2 text-sm">
        <span className="hidden text-muted-foreground sm:inline">
          Workspace
        </span>

        <ChevronRight className="hidden size-4 text-muted-foreground sm:block" />

        <span className="font-medium">
          {pageTitle}
        </span>
      </div>
      <div className="ml-auto flex items-center gap-3">
        <span className="hidden text-xs sm:inline">{user?.email} ({user?.role})</span>
        {error && <span role="alert" className="text-xs text-destructive">{error}</span>}
        <Button variant="outline" disabled={busy} onClick={leave}>Sign out</Button>
      </div>
    </header>
  );
}
