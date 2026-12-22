import { existsSync } from "node:fs";
import { defineConfig } from "vitest/config";

// The database tests (pnpm test:db). They need local Supabase running and
// seeded, so they are separate from the unit tests, which need nothing.

// A variable that is already set wins over the one in the file.
if (existsSync(".env.local")) process.loadEnvFile(".env.local");

export default defineConfig({
  // Reads the "@/*" alias from tsconfig.json.
  resolve: { tsconfigPaths: true },
  test: {
    environment: "node",
    include: ["tests/db/**/*.test.ts"],
    // The files share one database, so they take turns.
    fileParallelism: false,
  },
});
