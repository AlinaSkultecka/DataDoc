import { Activity } from "lucide-react";

export function SystemStatusPage() {
  return (
    <div className="space-y-6">
      <header>
        <h1 className="text-3xl font-semibold tracking-tight">
          System status
        </h1>

        <p className="mt-2 text-muted-foreground">
          Monitor backend services and scientific
          knowledge pool statistics.
        </p>
      </header>

      <section className="flex min-h-64 flex-col items-center justify-center rounded-xl border bg-card p-8 text-center">
        <Activity className="mb-4 size-10 text-citation" />

        <h2 className="text-lg font-semibold">
          Backend health
        </h2>

        <p className="mt-2 text-sm text-muted-foreground">
          API availability, database connectivity
          and vector storage statistics.
        </p>
      </section>
    </div>
  );
}