import {
  LoaderCircle,
  Database,
  Globe,
  ShieldCheck,
} from "lucide-react";

export function ResearchLoading() {
  return (
    <section
      role="status"
      aria-live="polite"
      className="space-y-6 rounded-xl border bg-card p-6"
    >
      <div className="flex items-center gap-4">
        <div className="flex size-12 shrink-0 items-center justify-center rounded-xl bg-accent">
          <LoaderCircle className="size-6 animate-spin text-citation" />
        </div>

        <div>
          <h2 className="font-semibold">
            Research in progress
          </h2>

          <p className="mt-1 text-sm text-muted-foreground">
            DataDoc is processing your research question.
          </p>
        </div>
      </div>

      <div className="grid gap-3 sm:grid-cols-3">
        <div className="flex items-center gap-2 rounded-lg border bg-background p-3">
          <Database className="size-4 shrink-0 text-citation" />

          <span className="text-xs">
            Knowledge retrieval
          </span>
        </div>

        <div className="flex items-center gap-2 rounded-lg border bg-background p-3">
          <Globe className="size-4 shrink-0 text-citation" />

          <span className="text-xs">
            Literature discovery
          </span>
        </div>

        <div className="flex items-center gap-2 rounded-lg border bg-background p-3">
          <ShieldCheck className="size-4 shrink-0 text-citation" />

          <span className="text-xs">
            Evidence assessment
          </span>
        </div>
      </div>

      <p className="text-xs text-muted-foreground">
        These are possible research operations.
        Actual execution details will be available
        when the research completes.
      </p>
    </section>
  );
}