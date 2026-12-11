import { describe, expect, it } from "vitest";

import { http, HttpResponse } from "msw";

import {
  getLiveness,
  getReadiness,
} from "@/api/health";

import { server } from "@tests/mocks/server";

import { API_URL } from "@tests/mocks/handlers";

describe("Health API", () => {
  it("returns the liveness status", async () => {
    const result = await getLiveness();

    expect(result.status).toBe("alive");
  });

  it("returns the readiness status", async () => {
    const result = await getReadiness();

    expect(result.status).toBe("ready");
  });

  it("returns dependency readiness checks", async () => {
    const result = await getReadiness();

    expect(result.checks).toEqual({
      configuration: "ready",
      database: "ready",
      pinecone: "ready",
    });
  });

  it("handles an unavailable dependency", async () => {
    server.use(
      http.get(
        `${API_URL}/health/ready`,
        () => {
          return HttpResponse.json(
            {
              status: "not_ready",

              checks: {
                configuration: "ready",
                database: "unavailable",
                pinecone: "ready",
              },
            },
            { status: 503 },
          );
        },
      ),
    );

    const result = await getReadiness();

    expect(result.status).toBe("not_ready");

    expect(result.checks.database)
      .toBe("unavailable");
  });

  it("handles liveness endpoint failures", async () => {
    server.use(
      http.get(
        `${API_URL}/health/live`,
        () => {
          return HttpResponse.json(
            {
              detail: "Service unavailable.",
            },
            { status: 500 },
          );
        },
      ),
    );

    await expect(
      getLiveness(),
    ).rejects.toMatchObject({
      status: 500,
    });
  });
});