import {
  describe,
  expect,
  it,
} from "vitest";

import {
  http,
  HttpResponse,
} from "msw";

import {
  ingestArticle,
  ingestBatch,
  ingestTopic,
} from "@/api/ingestion";

import { ApiError } from "@/api/errors";

import { server } from "@tests/mocks/server";

import { API_URL } from "@tests/mocks/handlers";

import {

  TEST_NAMESPACE,
  indexedIngestion,
  skippedIngestion,
  failedIngestion,
  successfulBatch,
  mixedBatch,
} from "@tests/fixtures/ingestion";

const ARTICLE_URL =
  `${API_URL}/api/v1/ingestion/article`;

const BATCH_URL =
  `${API_URL}/api/v1/ingestion/batch`;

const TOPIC_URL =
  `${API_URL}/api/v1/ingestion/topic`;

describe("Single article ingestion API", () => {
  it("successfully ingests a publication", async () => {
    server.use(
      http.post(ARTICLE_URL, () => {
        return HttpResponse.json(
          indexedIngestion,
        );
      }),
    );

    const result = await ingestArticle(
      { pmcid: "PMC123456" },

    );

    expect(result).toEqual(indexedIngestion);
    expect(result.status).toBe("indexed");
    expect(result.chunk_count).toBe(75);
  });

  it("sends the correct PMCID", async () => {
    let receivedBody: unknown;

    server.use(
      http.post(ARTICLE_URL, async ({ request }) => {
        receivedBody = await request.json();

        return HttpResponse.json(
          indexedIngestion,
        );
      }),
    );

    await ingestArticle(
      { pmcid: "PMC123456" },

    );

    expect(receivedBody).toEqual({
      pmcid: "PMC123456",
    });
  });

  it("does not send an API key in the request header", async () => {
    let receivedApiKey: string | null = null;

    server.use(
      http.post(ARTICLE_URL, ({ request }) => {
        receivedApiKey =
          request.headers.get("X-API-Key");

        return HttpResponse.json(
          indexedIngestion,
        );
      }),
    );

    await ingestArticle(
      { pmcid: "PMC123456" },

    );

    expect(receivedApiKey).toBeNull();
  });

  it("handles an already indexed publication", async () => {
    server.use(
      http.post(ARTICLE_URL, () => {
        return HttpResponse.json(
          skippedIngestion,
        );
      }),
    );

    const result = await ingestArticle(
      { pmcid: "PMC654321" },

    );

    expect(result.status).toBe("skipped");
    expect(result.chunk_count).toBe(50);
  });

  it("handles a failed publication result", async () => {
    server.use(
      http.post(ARTICLE_URL, () => {
        return HttpResponse.json(
          failedIngestion,
        );
      }),
    );

    const result = await ingestArticle(
      { pmcid: "PMC999999" },

    );

    expect(result.status).toBe("failed");
    expect(result.chunk_count).toBe(0);
    expect(result.error).toBe(
      "Publication ingestion failed.",
    );
  });

  it("returns the indexing namespace", async () => {
    server.use(
      http.post(ARTICLE_URL, () => {
        return HttpResponse.json(
          indexedIngestion,
        );
      }),
    );

    const result = await ingestArticle(
      { pmcid: "PMC123456" },

    );

    expect(result.namespace).toBe(
      TEST_NAMESPACE,
    );
  });

  it.each([
    [401, "Authentication required."],
    [409, "Ingestion is already running."],
    [422, "Invalid PMCID."],
    [500, "Internal server error."],
    [502, "External provider failed."],
    [503, "Ingestion is disabled."],
  ] as const)(
    "handles HTTP %i",
    async (status, message) => {
      server.use(
        http.post(ARTICLE_URL, () => {
          return HttpResponse.json(
            { detail: message },
            { status },
          );
        }),
      );

      await expect(
        ingestArticle(
          { pmcid: "PMC123456" },

        ),
      ).rejects.toMatchObject({
        name: "ApiError",
        status,
        message,
      });
    },
  );

  it("preserves the request ID on failure", async () => {
    server.use(
      http.post(ARTICLE_URL, () => {
        return HttpResponse.json(
          {
            detail: "Ingestion failed.",
          },
          {
            status: 500,
            headers: {
              "X-Request-ID":
                "ingestion-request-123",
            },
          },
        );
      }),
    );

    await expect(
      ingestArticle(
        { pmcid: "PMC123456" },

      ),
    ).rejects.toMatchObject({
      status: 500,
      requestId: "ingestion-request-123",
    });
  });

  it("handles a network failure", async () => {
    server.use(
      http.post(ARTICLE_URL, () => {
        return HttpResponse.error();
      }),
    );

    await expect(
      ingestArticle(
        { pmcid: "PMC123456" },

      ),
    ).rejects.toThrow();
  });
});

describe("Batch ingestion API", () => {
  it("successfully ingests a batch", async () => {
    server.use(
      http.post(BATCH_URL, () => {
        return HttpResponse.json(
          successfulBatch,
        );
      }),
    );

    const result = await ingestBatch(
      {
        pmcids: ["PMC123456"],
      },

    );

    expect(result).toEqual(successfulBatch);
    expect(result.indexed).toBe(1);
    expect(result.chunks_indexed).toBe(75);
  });

  it("sends all requested PMCIDs", async () => {
    let receivedBody: unknown;

    const pmcids = [
      "PMC123456",
      "PMC654321",
      "PMC999999",
    ];

    server.use(
      http.post(BATCH_URL, async ({ request }) => {
        receivedBody = await request.json();

        return HttpResponse.json(mixedBatch);
      }),
    );

    await ingestBatch(
      { pmcids },

    );

    expect(receivedBody).toEqual({
      pmcids,
    });
  });

  it("does not send an API key for batch ingestion", async () => {
    let receivedApiKey: string | null = null;

    server.use(
      http.post(BATCH_URL, ({ request }) => {
        receivedApiKey =
          request.headers.get("X-API-Key");

        return HttpResponse.json(
          successfulBatch,
        );
      }),
    );

    await ingestBatch(
      {
        pmcids: ["PMC123456"],
      },

    );

    expect(receivedApiKey).toBeNull();
  });

  it("handles mixed batch results", async () => {
    server.use(
      http.post(BATCH_URL, () => {
        return HttpResponse.json(mixedBatch);
      }),
    );

    const result = await ingestBatch(
      {
        pmcids: [
          "PMC123456",
          "PMC654321",
          "PMC999999",
        ],
      },

    );

    expect(result.total).toBe(3);
    expect(result.indexed).toBe(1);
    expect(result.skipped).toBe(1);
    expect(result.failed).toBe(1);
    expect(result.articles).toHaveLength(3);
    expect(result.chunks_indexed).toBe(75);
  });

  it("preserves individual publication results", async () => {
    server.use(
      http.post(BATCH_URL, () => {
        return HttpResponse.json(mixedBatch);
      }),
    );

    const result = await ingestBatch(
      {
        pmcids: [
          "PMC123456",
          "PMC654321",
          "PMC999999",
        ],
      },

    );

    expect(result.articles).toEqual([
      indexedIngestion,
      skippedIngestion,
      failedIngestion,
    ]);
  });

  it("handles a batch authentication error", async () => {
    server.use(
      http.post(BATCH_URL, () => {
        return HttpResponse.json(
          {
            detail: "Authentication required.",
          },
          {
            status: 401,
          },
        );
      }),
    );

    await expect(
      ingestBatch(
        {
          pmcids: ["PMC123456"],
        },
      ),
    ).rejects.toMatchObject({
      status: 401,
    });
  });

  it("handles a batch server error", async () => {
    server.use(
      http.post(BATCH_URL, () => {
        return HttpResponse.json(
          {
            detail: "Batch ingestion failed.",
          },
          {
            status: 500,
          },
        );
      }),
    );

    await expect(
      ingestBatch(
        {
          pmcids: ["PMC123456"],
        },

      ),
    ).rejects.toBeInstanceOf(ApiError);
  });

  it("handles a batch network failure", async () => {
    server.use(
      http.post(BATCH_URL, () => {
        return HttpResponse.error();
      }),
    );

    await expect(
      ingestBatch(
        {
          pmcids: ["PMC123456"],
        },

      ),
    ).rejects.toThrow();
  });
});

describe("Topic ingestion API", () => {
  const topicRequest = {
    query: "MASLD liver fibrosis",
    retmax: 5,
  };

  it("successfully ingests publications by topic", async () => {
    server.use(
      http.post(TOPIC_URL, () => {
        return HttpResponse.json(
          successfulBatch,
        );
      }),
    );

    const result = await ingestTopic(
      topicRequest,

    );

    expect(result).toEqual(successfulBatch);
  });

  it("sends the topic query and publication limit", async () => {
    let receivedBody: unknown;

    server.use(
      http.post(TOPIC_URL, async ({ request }) => {
        receivedBody = await request.json();

        return HttpResponse.json(
          successfulBatch,
        );
      }),
    );

    await ingestTopic(
      topicRequest,

    );

    expect(receivedBody).toEqual({
      query: "MASLD liver fibrosis",
      retmax: 5,
    });
  });

  it("does not send an API key for topic ingestion", async () => {
    let receivedApiKey: string | null = null;

    server.use(
      http.post(TOPIC_URL, ({ request }) => {
        receivedApiKey =
          request.headers.get("X-API-Key");

        return HttpResponse.json(
          successfulBatch,
        );
      }),
    );

    await ingestTopic(
      topicRequest,

    );

    expect(receivedApiKey).toBeNull();
  });

  it("handles a topic with no matching publications", async () => {
    server.use(
      http.post(TOPIC_URL, () => {
        return HttpResponse.json({
          total: 0,
          indexed: 0,
          skipped: 0,
          failed: 0,
          chunks_indexed: 0,
          namespace: TEST_NAMESPACE,
          articles: [],
        });
      }),
    );

    const result = await ingestTopic(
      topicRequest,

    );

    expect(result.total).toBe(0);
    expect(result.articles).toEqual([]);
  });

  it("handles an external provider failure", async () => {
    server.use(
      http.post(TOPIC_URL, () => {
        return HttpResponse.json(
          {
            detail: "Publication search failed.",
          },
          {
            status: 502,
          },
        );
      }),
    );

    await expect(
      ingestTopic(
        topicRequest,

      ),
    ).rejects.toMatchObject({
      status: 502,
      message: "Publication search failed.",
    });
  });

  it("handles an unavailable ingestion service", async () => {
    server.use(
      http.post(TOPIC_URL, () => {
        return HttpResponse.json(
          {
            detail: "Ingestion is disabled.",
          },
          {
            status: 503,
          },
        );
      }),
    );

    await expect(
      ingestTopic(
        topicRequest,

      ),
    ).rejects.toMatchObject({
      status: 503,
    });
  });

  it("handles a topic ingestion network failure", async () => {
    server.use(
      http.post(TOPIC_URL, () => {
        return HttpResponse.error();
      }),
    );

    await expect(
      ingestTopic(
        topicRequest,

      ),
    ).rejects.toThrow();
  });
});
