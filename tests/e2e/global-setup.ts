import { execFileSync } from "node:child_process";

const SUPABASE_HEALTH = "http://127.0.0.1:54321/auth/v1/health";

/** Runs once, before any test. */
export default async function globalSetup() {
  const isRunning = await fetch(SUPABASE_HEALTH).then(
    (response) => response.ok,
    () => false,
  );
  if (!isRunning) {
    throw new Error(
      "The browser tests need the local Supabase, and it is not answering. Start Docker, run `pnpm db:start`, then try again.",
    );
  }

  // The seed builds its weeks around the current day. The tests ask `weeks.ts`
  // for the same ones, also when the day changes while they run.
  process.env.E2E_SEEDED_AT = new Date().toISOString();

  // The same demo store every time, whatever was clicked since the last run.
  execFileSync("pnpm", ["db:seed"], { stdio: "inherit" });
}
