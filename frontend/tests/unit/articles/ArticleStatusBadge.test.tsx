import {
  describe,
  expect,
  it,
} from "vitest";

import {
  render,
  screen,
} from "@testing-library/react";

import {
  ArticleStatusBadge,
} from "@/features/articles/components/ArticleStatusBadge";

describe("ArticleStatusBadge", () => {
  it.each([
    ["discovered", "Discovered"],
    ["downloaded", "Downloaded"],
    ["processed", "Processed"],
    ["indexed", "Indexed"],
    ["failed", "Failed"],
  ] as const)(
    "renders the %s status correctly",
    (status, label) => {
      render(
        <ArticleStatusBadge status={status} />,
      );

      expect(
        screen.getByText(label),
      ).toBeInTheDocument();
    },
  );
});