import { describe, expect, it, vi } from "vitest";
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";

import {
  ArticleTable,
} from "@/features/articles/components/ArticleTable";

import {
  indexedArticle,
  exampleArticles,
} from "@tests/fixtures/articles";

function setup(articles = exampleArticles) {
  const onSelectArticle = vi.fn();

  render(
    <ArticleTable
      articles={articles}
      selectedPmcid={null}
      onSelectArticle={onSelectArticle}
    />,
  );

  return onSelectArticle;
}

describe("ArticleTable", () => {
  it("renders the publication title", () => {
    setup();

    expect(
      screen.getByText(indexedArticle.title!),
    ).toBeInTheDocument();
  });

  it("renders publication statuses", () => {
    setup();

    expect(
      screen.getByText("Indexed"),
    ).toBeInTheDocument();

    expect(
      screen.getByText("Failed"),
    ).toBeInTheDocument();
  });

  it("renders indexed chunk counts", () => {
    setup();

    expect(
      screen.getByText("75"),
    ).toBeInTheDocument();
  });

  it("handles an empty article list", () => {
    setup([]);

    expect(
      screen.getByText("No publications found"),
    ).toBeInTheDocument();
  });

  it("displays a fallback title when metadata is missing", () => {
    setup();

    expect(
      screen.getByText("Publication PMC654321"),
    ).toBeInTheDocument();
  });

  it("selects the correct article when details is clicked", async () => {
    const user = userEvent.setup();
    const onSelectArticle = setup();

    await user.click(
      screen.getByRole("button", {
        name: "View details for PMC123456",
      }),
    );

    expect(onSelectArticle)
      .toHaveBeenCalledWith("PMC123456");
  });
});