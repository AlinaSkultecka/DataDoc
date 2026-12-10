export class ApiError extends Error {
  readonly status: number;
  readonly requestId: string | null;

  constructor(
    message: string,
    status: number,
    requestId: string | null = null,
  ) {
    super(message);

    this.name = "ApiError";
    this.status = status;
    this.requestId = requestId;
  }
}

function extractErrorMessage(
  error: unknown,
  fallback: string,
): string {
  if (
    typeof error === "object" &&
    error !== null &&
    "detail" in error
  ) {
    const detail = error.detail;

    if (typeof detail === "string") {
      return detail;
    }

    if (Array.isArray(detail)) {
      const messages = detail
        .map((item: unknown) => {
          if (
            typeof item === "object" &&
            item !== null &&
            "msg" in item &&
            typeof item.msg === "string"
          ) {
            return item.msg;
          }

          return null;
        })
        .filter(
          (message): message is string =>
            message !== null,
        );

      if (messages.length > 0) {
        return messages.join("; ");
      }
    }
  }

  return fallback;
}

export function createApiError(
  response: Response,
  error: unknown,
): ApiError {
  return new ApiError(
    extractErrorMessage(
      error,
      `Request failed with status ${response.status}.`,
    ),
    response.status,
    response.headers.get("X-Request-ID"),
  );
}

export function getErrorMessage(
  error: unknown,
): string {
  if (error instanceof ApiError) {
    return error.message;
  }

  if (error instanceof TypeError) {
    return "Unable to connect to the API. Check the backend connection.";
  }

  if (error instanceof Error) {
    return error.message;
  }

  return "An unexpected error occurred.";
}