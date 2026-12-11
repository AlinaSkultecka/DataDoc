
import { defineConfig, devices } from "@playwright/test";

export default defineConfig({
  // Browser tests location.
  testDir: "./tests/e2e",

  use: {
    baseURL: "http://127.0.0.1:5174",
    trace: "off",
  },

  projects: [
    {
      name: "chromium",
      use: {
        ...devices["Desktop Chrome"],
      },
    },
  ],

  webServer: {
    command:
      "npm run dev -- --host 127.0.0.1 --port 5174 --strictPort",

    url: "http://127.0.0.1:5174",

    reuseExistingServer: false,

    // Separate API address for mocked browser tests.
    env: {
      VITE_API_BASE_URL: "http://127.0.0.1:8999",
    },
  },
});
