
import { LoaderCircle } from "lucide-react";

export function ResearchLoading() {
  return (
    <section
      role="status"
      aria-live="polite"
      className="rounded-xl border bg-card p-6"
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
    </section>
  );
}
