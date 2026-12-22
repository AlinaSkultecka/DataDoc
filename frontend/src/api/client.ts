import createClient from "openapi-fetch";

import type { paths } from "@/types/api.generated";

const configuredBaseUrl =
  import.meta.env.VITE_API_BASE_URL?.trim() ||
  "http://127.0.0.1:8000";

// Azure uses the same public HTTPS origin for React and FastAPI.
// The existing local URL remains unchanged.
const baseUrl = configuredBaseUrl === "/"
  ? window.location.origin
  : configuredBaseUrl;

export const apiClient = createClient<paths>({
  baseUrl: baseUrl.replace(/\/+$/, ""),

  credentials: "include",
  headers: {
    Accept: "application/json",
  },

  // Resolve fetch at request time so MSW
  // can intercept requests during testing.
  fetch: async (request) => {
    const response = await globalThis.fetch(request);
    if (response.status === 401) window.dispatchEvent(new Event("datadoc:unauthorized"));
    return response;
  },
});
