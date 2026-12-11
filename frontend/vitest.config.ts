import path from "node:path";
import { defineConfig } from "vitest/config";
import react from "@vitejs/plugin-react";

export default defineConfig({
  plugins: [react()],

  resolve: {
    alias: {
        "@": path.resolve(import.meta.dirname, "./src"),
        "@tests": path.resolve(import.meta.dirname, "./tests"),
    },
    },

  test: {
    environment: "jsdom",

    globals: false,

    setupFiles: ["./tests/setup.ts"],

    include: [
    "tests/unit/**/*.test.{ts,tsx}",
    "tests/integration/**/*.test.{ts,tsx}",
    ],

    clearMocks: true,
    restoreMocks: true,

    coverage: {
      provider: "v8",

      reporter: [
        "text",
        "html",
        "json-summary",
      ],

      reportsDirectory: "./coverage",

      include: [
        "src/api/**/*.{ts,tsx}",
        "src/hooks/**/*.{ts,tsx}",
        "src/features/**/*.{ts,tsx}",
        "src/pages/**/*.{ts,tsx}",
        "src/layouts/**/*.{ts,tsx}",
      ],

      exclude: [
        "**/*.test.ts",
        "**/*.test.tsx",
        "**/*.d.ts",
      ],
    },
  },
});