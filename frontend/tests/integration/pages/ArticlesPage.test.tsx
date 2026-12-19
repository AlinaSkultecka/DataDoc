import {
  describe,
  expect,
  it,
} from "vitest";

import {
  screen,
  within,
  waitFor,
} from "@testing-library/react";

import userEvent from "@testing-library/user-event";

import {
  http,
  HttpResponse,
} from "msw";

import { ArticlesPage } from "@/pages/ArticlesPage";

import { renderWithProviders } from "@tests/test-utils";
import { server } from "@tests/mocks/server";
import { API_URL } from "@tests/mocks/handlers";

import {
  indexedArticle,
  failedArticle,
} from "@tests/fixtures/articles";


describe("ArticlesPage integration", () => {

  it("loads the article library", async () => {
    renderWithProviders(<ArticlesPage />);

    expect(
      screen.getByRole("heading", {
        name: "Article library",
      }),
    ).toBeInTheDocument();

    expect(
      await screen.findByText(indexedArticle.title!),
    ).toBeInTheDocument();

    expect(
      screen.getByText(
        `Publication ${failedArticle.pmcid}`,
      ),
    ).toBeInTheDocument();
  });


  it("loads publication statistics", async () => {
    renderWithProviders(<ArticlesPage />);

    const label = screen.getByText(
      "Total publications",
    );

    const card = label.closest("article")!;

    expect(
      await within(card).findByText("2"),
    ).toBeInTheDocument();
  });


  it("searches publications by PMCID", async () => {
    const user = userEvent.setup();

    renderWithProviders(<ArticlesPage />);

    await screen.findByText(indexedArticle.title!);

    // Search using the publication search input.
    await user.type(
      screen.getByRole("searchbox", {
        name: "Search publications",
      }),
      indexedArticle.pmcid,
    );

    await waitFor(() => {
      expect(
        screen.getByText("1 matching publications"),
      ).toBeInTheDocument();
    });

    // Verify that unrelated publications are excluded.
    expect(
      screen.queryByText(
        `Publication ${failedArticle.pmcid}`,
      ),
    ).not.toBeInTheDocument();
  });


  it("filters publications by indexing status", async () => {
    const user = userEvent.setup();

    renderWithProviders(<ArticlesPage />);

    await screen.findByText(indexedArticle.title!);

    await user.selectOptions(
      screen.getByRole("combobox", {
        name: "Indexing status",
      }),
      "failed",
    );

    await waitFor(() => {
      expect(
        screen.queryByText(indexedArticle.title!),
      ).not.toBeInTheDocument();
    });

    expect(
      screen.getByText(
        `Publication ${failedArticle.pmcid}`,
      ),
    ).toBeInTheDocument();
  });


  it("handles empty search results", async () => {
    const user = userEvent.setup();

    renderWithProviders(<ArticlesPage />);

    await screen.findByText(indexedArticle.title!);

    await user.type(
      screen.getByRole("searchbox", {
        name: "Search publications",
      }),
      "NONEXISTENT",
    );

    expect(
      await screen.findByText(
        "No publications found",
      ),
    ).toBeInTheDocument();
  });


  it("resets active filters", async () => {
    const user = userEvent.setup();

    renderWithProviders(<ArticlesPage />);

    await screen.findByText(indexedArticle.title!);

    await user.selectOptions(
      screen.getByRole("combobox", {
        name: "Indexing status",
      }),
      "failed",
    );

    await waitFor(() => {
      expect(
        screen.queryByText(indexedArticle.title!),
      ).not.toBeInTheDocument();
    });

    await user.click(
      screen.getByRole("button", {
        name: "Reset",
      }),
    );

    expect(
      await screen.findByText(indexedArticle.title!),
    ).toBeInTheDocument();
  });


  it("loads individual publication details", async () => {
    const user = userEvent.setup();

    renderWithProviders(<ArticlesPage />);

    await screen.findByText(indexedArticle.title!);

    await user.click(
      screen.getByRole("button", {
        name: `View details for ${indexedArticle.pmcid}`,
      }),
    );

    expect(
      await screen.findByText(
        `DOI: ${indexedArticle.doi}`,
      ),
    ).toBeInTheDocument();

    expect(
      screen.getByRole("link", {
        name: "Open DOI",
      }),
    ).toBeInTheDocument();
  });


  it("closes publication details", async () => {
    const user = userEvent.setup();

    renderWithProviders(<ArticlesPage />);

    await screen.findByText(indexedArticle.title!);

    await user.click(
      screen.getByRole("button", {
        name: `View details for ${indexedArticle.pmcid}`,
      }),
    );

    await screen.findByText(
      `DOI: ${indexedArticle.doi}`,
    );

    await user.click(
      screen.getByRole("button", {
        name: "Close publication details",
      }),
    );

    expect(
      screen.queryByRole("heading", {
        name: "Publication details",
      }),
    ).not.toBeInTheDocument();
  });


  it("handles article API failures", async () => {
    server.use(
      http.get(
        `${API_URL}/api/v1/articles`,
        () => {
          return HttpResponse.json(
            {
              detail: "Article service unavailable.",
            },
            {
              status: 500,
            },
          );
        },
      ),
    );

    renderWithProviders(<ArticlesPage />);

    expect(
      await screen.findByText(
        "Unable to load article library",
      ),
    ).toBeInTheDocument();

    expect(
      screen.getByText(
        "Article service unavailable.",
      ),
    ).toBeInTheDocument();
  });

});