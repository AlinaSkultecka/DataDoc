import type { Article } from "@/api/articles";


interface ArticleStatusBadgeProps {
  status: Article["status"];
}


// Map backend statuses to simplified UI statuses.
const statusConfig = {
  discovered: {
    label: "Pending",
    className: "publication-pending",
  },

  downloaded: {
    label: "Pending",
    className: "publication-pending",
  },

  processed: {
    label: "Pending",
    className: "publication-pending",
  },

  indexed: {
    label: "Indexed",
    className: "publication-indexed",
  },

  failed: {
    label: "Failed",
    className: "publication-failed",
  },
};


export function ArticleStatusBadge({
  status,
}: ArticleStatusBadgeProps) {
  const config = statusConfig[status];

  return (
    <span
      className={`publication-badge ${config.className}`}
    >
      {config.label}
    </span>
  );
}