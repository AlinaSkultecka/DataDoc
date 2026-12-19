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
    ["discovered", "Pending"],
    ["downloaded", "Pending"],
    ["processed", "Pending"],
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