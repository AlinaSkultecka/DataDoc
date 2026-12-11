import { describe, expect, it } from "vitest";

import { http, HttpResponse } from "msw";

import {
  getStatistics,
} from "@/api/statistics";

import { server } from "@tests/mocks/server";

import {
  API_URL,
  exampleStatistics,
} from "@tests/mocks/handlers";

describe("Statistics API", () => {
  it("retrieves registry statistics", async () => {
    const result = await getStatistics();

    expect(result).toEqual(exampleStatistics);
  });

  it("returns the active namespace", async () => {
    const result = await getStatistics();

    expect(result.namespace)
      .toBe("test-namespace");
  });

  it("returns matching vector counts", async () => {
    const result = await getStatistics();

    expect(result.registered_chunks).toBe(75);

    expect(result.pinecone_vectors).toBe(75);

    expect(result.vector_count_matches)
      .toBe(true);
  });

  it("handles unavailable Pinecone statistics", async () => {
    server.use(
      http.get(
        `${API_URL}/api/v1/statistics`,
        () => {
          return HttpResponse.json({
            ...exampleStatistics,

            pinecone_vectors: null,

            vector_count_matches: null,
          });
        },
      ),
    );

    const result = await getStatistics();

    expect(result.pinecone_vectors).toBeNull();

    expect(result.vector_count_matches).toBeNull();
  });

  it("handles backend failures", async () => {
    server.use(
      http.get(
        `${API_URL}/api/v1/statistics`,
        () => {
          return HttpResponse.json(
            {
              detail: "Statistics unavailable.",
            },
            { status: 500 },
          );
        },
      ),
    );

    await expect(
      getStatistics(),
    ).rejects.toMatchObject({
      status: 500,
    });
  });
});