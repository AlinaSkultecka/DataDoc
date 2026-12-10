import { Download } from "lucide-react";

export function IngestionPage() {
  return (
    <div className="space-y-6">
      <header>
        <h1 className="text-3xl font-semibold tracking-tight">
          Ingestion dashboard
        </h1>

        <p className="mt-2 text-muted-foreground">
          Discover, download and index scientific
          publications.
        </p>
      </header>

      <section className="flex min-h-64 flex-col items-center justify-center rounded-xl border bg-card p-8 text-center">
        <Download className="mb-4 size-10 text-citation" />

        <h2 className="text-lg font-semibold">
          Expand your knowledge pool
        </h2>

        <p className="mt-2 text-sm text-muted-foreground">
          Single publication, batch and research
          topic ingestion.
        </p>
      </section>
    </div>
  );
}