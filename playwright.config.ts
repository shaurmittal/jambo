import { defineConfig, devices } from "@playwright/test";
import { OWNER_SESSION } from "./tests/e2e/helpers";

const baseURL = "http://localhost:3000";
const TODAY_TESTS = "today.spec.ts";
const SUGGESTION_TESTS = "schedule-suggestions.spec.ts";

export default defineConfig({
  testDir: "tests/e2e",
  forbidOnly: !!process.env.CI,
  reporter: "list",
  // Longer than Playwright's own 30 and 5 seconds. A development server that
  // just started builds each page on its first visit, and CI is slower than a
  // laptop. A step that works is done long before.
  timeout: 90_000,
  expect: { timeout: 15_000 },
  // Checks that Supabase is running and rebuilds the demo store.
  globalSetup: "./tests/e2e/global-setup.ts",
  // Puts the demo stores back to how the seed builds them.
  globalTeardown: "./tests/e2e/global-teardown.ts",
  use: {
    baseURL,
    // Without a limit, a click on something that is covered up waits until the
    // whole test runs out of time, and "openWith" never gets to try again.
    actionTimeout: 15_000,
  },
  projects: [
    // Signs in once as each owner and as a staff member, and saves the sessions.
    { name: "setup", testMatch: "owner-session.setup.ts" },
    // Every other test starts signed in as the demo owner, unless it says
    // something else.
    {
      name: "chromium",
      testIgnore: [TODAY_TESTS, SUGGESTION_TESTS],
      use: { ...devices["Desktop Chrome"], storageState: OWNER_SESSION },
      dependencies: ["setup"],
    },
    // Last, because approving a suggestion changes the week that the Schedule
    // tests look at. To run only this one: --project=today --no-deps, after the
    // sessions were saved once.
    {
      name: "today",
      testMatch: TODAY_TESTS,
      use: { ...devices["Desktop Chrome"], storageState: OWNER_SESSION },
      dependencies: ["chromium"],
    },
    // After that one, and not beside it: both approve the same suggestion.
    {
      name: "suggestions",
      testMatch: SUGGESTION_TESTS,
      use: { ...devices["Desktop Chrome"], storageState: OWNER_SESSION },
      dependencies: ["today"],
    },
  ],
  webServer: {
    command: "pnpm dev",
    url: baseURL,
    reuseExistingServer: !process.env.CI,
  },
});
