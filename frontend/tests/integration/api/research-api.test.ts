import { describe, expect, it } from "vitest";

import { http, HttpResponse } from "msw";

import { runResearch } from "@/api/research";

import { ApiError } from "@/api/errors";

import { server } from "@tests/mocks/server";

import { API_URL } from "@tests/mocks/handlers";

import {
  exampleResearch,
} from "@tests/fixtures/research";

describe("Research API", () => {
  it("submits a research question", async () => {
    const question = "What is liver fibrosis?";

    const result = await runResearch({
      question,
    });

    expect(result.question).toBe(question);
  });

  it("returns the research answer", async () => {
    const result = await runResearch({
      question: "Example question",
    });

    expect(result.answer)
      .toBe(exampleResearch.answer);
  });

  it("returns supporting publications", async () => {
    const result = await runResearch({
      question: "Example question",
    });

    expect(result.literature_sources)
      .toHaveLength(1);

    expect(
      result.literature_sources?.[0]
        ?.supporting_passages?.[0]?.source_id,
    ).toBe("S1");
  });

  it("returns the research trace", async () => {
    const result = await runResearch({
      question: "Example question",
    });

    expect(result.research.strategy)
      .toBe("semantic");

    expect(result.research.retrieved_chunk_count)
      .toBe(1);
  });

  it("handles insufficient evidence", async () => {
    server.use(
      http.post(
        `${API_URL}/api/v1/research`,
        () => {
          return HttpResponse.json({
            ...exampleResearch,

            evidence_sufficient: false,

            answer: "Insufficient evidence.",

            literature_sources: [],
          });
        },
      ),
    );

    const result = await runResearch({
      question: "Unsupported question",
    });

    expect(result.evidence_sufficient)
      .toBe(false);

    expect(result.literature_sources)
      .toEqual([]);
  });

  it("handles validation errors", async () => {
    await expect(
      runResearch({ question: "" }),
    ).rejects.toBeInstanceOf(ApiError);
  });

  it("handles backend errors and request IDs", async () => {
    server.use(
      http.post(
        `${API_URL}/api/v1/research`,
        () => {
          return HttpResponse.json(
            {
              detail: "Research request failed.",
            },
            {
              status: 500,

              headers: {
                "X-Request-ID": "test-request-123",
              },
            },
          );
        },
      ),
    );

    await expect(
      runResearch({
        question: "Example question",
      }),
    ).rejects.toMatchObject({
      status: 500,

      message: "Research request failed.",

      requestId: "test-request-123",
    });
  });

  it("handles network failures", async () => {
    server.use(
      http.post(
        `${API_URL}/api/v1/research`,
        () => HttpResponse.error(),
      ),
    );

    await expect(
      runResearch({
        question: "Example question",
      }),
    ).rejects.toThrow();
  });
});