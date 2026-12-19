import { AlertTriangle } from "lucide-react";

interface ResearchWarningsProps {
  warnings: string[];
}

export function ResearchWarnings({
  warnings,
}: ResearchWarningsProps) {
  if (warnings.length === 0) {
    return null;
  }

  return (
    <section
      role="status"
      className="rounded-xl border border-warning/30 bg-warning/5 p-5"
    >
      <div className="flex items-center gap-3">
        <AlertTriangle className="size-5 shrink-0 text-warning" />

        <h2 className="font-semibold text-warning">
          Research warnings
        </h2>
      </div>

      <ul className="mt-3 list-disc space-y-2 pl-5 text-sm text-muted-foreground">
        {warnings.map((warning, index) => (
          <li key={`${index}-${warning}`}>
            {warning}
          </li>
        ))}
      </ul>
    </section>
  );
}