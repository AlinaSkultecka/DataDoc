import { Library } from "lucide-react";

export function ArticlesPage() {
  return (
    <div className="space-y-6">
      <header>
        <h1 className="text-3xl font-semibold tracking-tight">
          Article library
        </h1>

        <p className="mt-2 text-muted-foreground">
          Browse and search publications in your
          scientific knowledge pool.
        </p>
      </header>

      <section className="flex min-h-64 flex-col items-center justify-center rounded-xl border bg-card p-8 text-center">
        <Library className="mb-4 size-10 text-citation" />

        <h2 className="text-lg font-semibold">
          Scientific publications
        </h2>

        <p className="mt-2 text-sm text-muted-foreground">
          The article library will be connected to
          the backend API.
        </p>
      </section>
    </div>
  );
}