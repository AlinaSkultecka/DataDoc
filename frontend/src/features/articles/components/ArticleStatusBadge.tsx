import type { Article } from "@/features/articles/api/articles";

interface ArticleStatusBadgeProps {
  status: Article["status"];
}

const statusConfig = {
  discovered: {
    label: "Discovered",
    className: "bg-secondary text-muted-foreground",
  },
  downloaded: {
    label: "Downloaded",
    className: "bg-info/10 text-info",
  },
  processed: {
    label: "Processed",
    className: "bg-warning/10 text-warning",
  },
  indexed: {
    label: "Indexed",
    className: "bg-success/10 text-success",
  },
  failed: {
    label: "Failed",
    className: "bg-destructive/10 text-destructive",
  },
};

export function ArticleStatusBadge({
  status,
}: ArticleStatusBadgeProps) {
  const config = statusConfig[status];

  return (
    <span
      className={`inline-flex rounded-md px-2 py-1 text-xs font-medium ${config.className}`}
    >
      {config.label}
    </span>
  );
}