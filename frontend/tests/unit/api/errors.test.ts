import {
  describe,
  expect,
  it,
} from "vitest";

import {
  ApiError,
  createApiError,
  getErrorMessage,
} from "@/api/errors";

describe("ApiError", () => {
  it("creates an API error with the correct properties", () => {
    const error = new ApiError(
      "Request failed.",
      500,
      "request-123",
    );

    expect(error).toBeInstanceOf(Error);
    expect(error).toBeInstanceOf(ApiError);
    expect(error.name).toBe("ApiError");
    expect(error.message).toBe("Request failed.");
    expect(error.status).toBe(500);
    expect(error.requestId).toBe("request-123");
  });

  it("defaults the request ID to null", () => {
    const error = new ApiError(
      "Request failed.",
      500,
    );

    expect(error.requestId).toBeNull();
  });
});

describe("createApiError", () => {
  it("extracts a string error detail", () => {
    const response = new Response(null, {
      status: 500,
    });

    const error = createApiError(response, {
      detail: "Internal server error.",
    });

    expect(error).toBeInstanceOf(ApiError);
    expect(error.message).toBe(
      "Internal server error.",
    );
    expect(error.status).toBe(500);
  });

  it("extracts the request ID from response headers", () => {
    const response = new Response(null, {
      status: 500,
      headers: {
        "X-Request-ID": "test-request-123",
      },
    });

    const error = createApiError(response, {
      detail: "Request failed.",
    });

    expect(error.requestId).toBe(
      "test-request-123",
    );
  });

  it("handles a missing request ID header", () => {
    const response = new Response(null, {
      status: 500,
    });

    const error = createApiError(response, {
      detail: "Request failed.",
    });

    expect(error.requestId).toBeNull();
  });

  it("extracts a FastAPI validation error", () => {
    const response = new Response(null, {
      status: 422,
    });

    const error = createApiError(response, {
      detail: [
        {
          loc: ["body", "question"],
          msg: "Field required",
          type: "missing",
        },
      ],
    });

    expect(error.status).toBe(422);
    expect(error.message).toBe("Field required");
  });

  it("combines multiple validation errors", () => {
    const response = new Response(null, {
      status: 422,
    });

    const error = createApiError(response, {
      detail: [
        {
          msg: "Question is required.",
        },
        {
          msg: "Invalid input.",
        },
      ],
    });

    expect(error.message).toBe(
      "Question is required.; Invalid input.",
    );
  });

  it("ignores malformed validation error entries", () => {
    const response = new Response(null, {
      status: 422,
    });

    const error = createApiError(response, {
      detail: [
        null,
        "Invalid entry",
        {},
        { msg: 123 },
        { msg: "Valid error message." },
      ],
    });

    expect(error.message).toBe(
      "Valid error message.",
    );
  });

  it.each([
    null,
    undefined,
    "Unexpected response",
    {},
    { detail: null },
    { detail: 123 },
    { detail: {} },
    { detail: [] },
    { detail: [{ msg: 123 }] },
  ])(
    "uses a fallback for malformed error data: %j",
    (errorData) => {
      const response = new Response(null, {
        status: 500,
      });

      const error = createApiError(
        response,
        errorData,
      );

      expect(error.message).toBe(
        "Request failed with status 500.",
      );
    },
  );

  it.each([
    [401, "Invalid or missing API key."],
    [409, "Ingestion is already running."],
    [422, "Invalid input."],
    [500, "Internal server error."],
    [502, "External provider failed."],
    [503, "Ingestion is disabled."],
  ] as const)(
    "preserves HTTP status %i and its error message",
    (status, message) => {
      const response = new Response(null, {
        status,
      });

      const error = createApiError(response, {
        detail: message,
      });

      expect(error.status).toBe(status);
      expect(error.message).toBe(message);
    },
  );
});

describe("getErrorMessage", () => {
  it("returns the message from an ApiError", () => {
    const error = new ApiError(
      "Invalid API key.",
      401,
    );

    expect(getErrorMessage(error)).toBe(
      "Invalid API key.",
    );
  });

  it("returns a connection message for a TypeError", () => {
    const error = new TypeError(
      "Failed to fetch",
    );

    expect(getErrorMessage(error)).toBe(
      "Unable to connect to the API. Check the backend connection.",
    );
  });

  it("returns the message from a standard Error", () => {
    const error = new Error(
      "Unexpected processing failure.",
    );

    expect(getErrorMessage(error)).toBe(
      "Unexpected processing failure.",
    );
  });

  it.each([
    null,
    undefined,
    123,
    "Unknown error",
    {},
  ])(
    "returns a generic message for unknown errors: %j",
    (error) => {
      expect(getErrorMessage(error)).toBe(
        "An unexpected error occurred.",
      );
    },
  );
});