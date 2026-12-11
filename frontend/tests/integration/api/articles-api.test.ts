import { describe, expect, it } from "vitest";

import { http, HttpResponse } from "msw";

import {
  getArticles,
  getArticle,
} from "@/features/articles/api/articles";

import { ApiError } from "@/api/errors";

import { server } from "@tests/mocks/server";

import { API_URL } from "@tests/mocks/handlers";

import {
  indexedArticle,
  failedArticle,
} from "@tests/fixtures/articles";

describe("Articles API", () => {
  it("retrieves all registered publications", async () => {
    const result = await getArticles();

    expect(result.total).toBe(2);

    expect(result.items).toHaveLength(2);
  });

  it("filters publications by PMCID", async () => {
    const result = await getArticles({
      search: indexedArticle.pmcid,
    });

    expect(result.total).toBe(1);

    expect(result.items?.[0]?.pmcid)
      .toBe(indexedArticle.pmcid);
  });

  it("filters publications by title", async () => {
    const result = await getArticles({
      search: "scientific publication",
    });

    expect(result.total).toBe(1);

    expect(result.items?.[0]?.pmcid)
      .toBe(indexedArticle.pmcid);
  });

  it("filters indexed publications", async () => {
    const result = await getArticles({
      status: "indexed",
    });

    expect(result.items).toEqual([
      indexedArticle,
    ]);
  });

  it("filters failed publications", async () => {
    const result = await getArticles({
      status: "failed",
    });

    expect(result.items).toEqual([
      failedArticle,
    ]);
  });

  it("filters by namespace", async () => {
    const result = await getArticles({
      namespace: "test-namespace",
    });

    expect(result.total).toBe(1);

    expect(result.items?.[0]?.pmcid)
      .toBe(indexedArticle.pmcid);
  });

  it("supports server-side pagination", async () => {
    const result = await getArticles({
      page: 2,
      page_size: 1,
    });

    expect(result.page).toBe(2);

    expect(result.total_pages).toBe(2);

    expect(result.items).toEqual([
      failedArticle,
    ]);
  });

  it("returns an empty result for unknown searches", async () => {
    const result = await getArticles({
      search: "NONEXISTENT",
    });

    expect(result.total).toBe(0);

    expect(result.items).toEqual([]);
  });

  it("retrieves individual publication details", async () => {
    const result = await getArticle(
      indexedArticle.pmcid,
    );

    expect(result).toEqual(indexedArticle);
  });

  it("handles an unknown publication", async () => {
    await expect(
      getArticle("PMC999999"),
    ).rejects.toBeInstanceOf(ApiError);
  });

  it("handles backend failures", async () => {
    server.use(
      http.get(
        `${API_URL}/api/v1/articles`,
        () => {
          return HttpResponse.json(
            {
              detail: "Internal server error.",
            },
            { status: 500 },
          );
        },
      ),
    );

    await expect(
      getArticles(),
    ).rejects.toMatchObject({
      status: 500,
      message: "Internal server error.",
    });
  });
});