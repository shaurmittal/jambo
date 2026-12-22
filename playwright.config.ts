import { defineConfig, devices } from "@playwright/test";
import { OWNER_SESSION } from "./tests/e2e/helpers";

const baseURL = "http://localhost:3000";

export default defineConfig({
  testDir: "tests/e2e",
  forbidOnly: !!process.env.CI,
  reporter: "list",
  // Checks that Supabase is running and rebuilds the demo store.
  globalSetup: "./tests/e2e/global-setup.ts",
  use: { baseURL },
  projects: [
    // Signs in as the demo owner once and saves the session to a file.
    { name: "setup", testMatch: "owner-session.setup.ts" },
    // Every other test starts with that session, so it starts signed in.
    {
      name: "chromium",
      use: { ...devices["Desktop Chrome"], storageState: OWNER_SESSION },
      dependencies: ["setup"],
    },
  ],
  webServer: {
    command: "pnpm dev",
    url: baseURL,
    reuseExistingServer: !process.env.CI,
  },
});
