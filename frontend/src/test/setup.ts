import "@testing-library/jest-dom/vitest";

import {
  beforeAll,
  afterAll,
  afterEach,
  vi,
} from "vitest";

import { cleanup } from "@testing-library/react";

import { server } from "@/test/mocks/server";

beforeAll(() => {
  server.listen({
    onUnhandledFrame: "error",
  });
});

afterEach(() => {
  cleanup();
  server.resetHandlers();
});

afterAll(() => {
  server.close();
});

Object.defineProperty(
  HTMLElement.prototype,
  "scrollIntoView",
  {
    configurable: true,
    writable: true,
    value: vi.fn(),
  },
);

Object.defineProperty(window, "matchMedia", {
  configurable: true,
  writable: true,

  value: vi.fn().mockImplementation(
    (query: string) => ({
      matches: false,
      media: query,
      onchange: null,
      addListener: vi.fn(),
      removeListener: vi.fn(),
      addEventListener: vi.fn(),
      removeEventListener: vi.fn(),
      dispatchEvent: vi.fn(),
    }),
  ),
});