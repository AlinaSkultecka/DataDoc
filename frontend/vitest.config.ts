import path from "node:path";
import { defineConfig } from "vitest/config";
import react from "@vitejs/plugin-react";

export default defineConfig({
  plugins: [react()],

  resolve: {
    alias: {
      "@": path.resolve(import.meta.dirname, "./src"),
    },
  },

  test: {
    environment: "jsdom",

    globals: false,

    setupFiles: ["./src/test/setup.ts"],

    include: [
      "src/**/*.test.ts",
      "src/**/*.test.tsx",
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