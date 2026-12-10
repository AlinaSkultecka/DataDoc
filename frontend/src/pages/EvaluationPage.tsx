import { ChartNoAxesCombined } from "lucide-react";

export function EvaluationPage() {
  return (
    <div className="space-y-6">
      <header>
        <h1 className="text-3xl font-semibold tracking-tight">
          Retrieval evaluation
        </h1>

        <p className="mt-2 text-muted-foreground">
          Explore historical retrieval performance
          and compare retrieval strategies.
        </p>
      </header>

      <section className="flex min-h-64 flex-col items-center justify-center rounded-xl border bg-card p-8 text-center">
        <ChartNoAxesCombined className="mb-4 size-10 text-citation" />

        <h2 className="text-lg font-semibold">
          RAG evaluation results
        </h2>

        <p className="mt-2 text-sm text-muted-foreground">
          Historical semantic and diversified
          retrieval benchmarks.
        </p>
      </section>
    </div>
  );
}