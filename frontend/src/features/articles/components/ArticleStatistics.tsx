import {
  Library,
  CheckCircle,
  AlertTriangle,
  Database,
} from "lucide-react";

import { useStatistics } from "@/hooks/useStatistics";

export function ArticleStatistics() {
  const statistics = useStatistics();

  const data = statistics.data;

  const items = [
    {
      label: "Total publications",
      value: data?.total_articles,
      icon: Library,
      color: "text-citation",
    },
    {
      label: "Indexed publications",
      value: data?.articles_by_status.indexed ?? (
        data ? 0 : undefined
      ),
      icon: CheckCircle,
      color: "text-success",
    },
    {
      label: "Failed publications",
      value: data?.articles_by_status.failed ?? (
        data ? 0 : undefined
      ),
      icon: AlertTriangle,
      color: "text-destructive",
    },
    {
      label: "Registered chunks",
      value: data?.registered_chunks,
      icon: Database,
      color: "text-info",
    },
  ];

  return (
    <section className="space-y-3">
      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        {items.map((item) => {
          const Icon = item.icon;

          return (
            <article
              key={item.label}
              className="space-y-3 rounded-xl border bg-card p-5"
            >
              <div className="flex items-center justify-between gap-2">
                <p className="text-xs font-medium text-muted-foreground">
                  {item.label}
                </p>

                <Icon className={`size-5 ${item.color}`} />
              </div>

              <p className="text-3xl font-semibold tabular-nums">
                {item.value?.toLocaleString() ?? "—"}
              </p>
            </article>
          );
        })}
      </div>

      {statistics.isError && (
        <p role="alert" className="text-xs text-warning">
          Publication statistics could not be loaded.
        </p>
      )}

      {statistics.isPending && (
        <p role="status" className="text-xs text-muted-foreground">
          Loading publication statistics...
        </p>
      )}

      {data && (
        <p className="text-xs text-muted-foreground">
          Publication counts cover the complete registry.
          Registered chunks belong to the active namespace:{" "}
          <span className="font-mono">{data.namespace}</span>
        </p>
      )}
    </section>
  );
}