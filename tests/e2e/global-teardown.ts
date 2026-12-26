import { execFileSync } from "node:child_process";

/**
 * Runs once, after every test. The tests leave shifts, posted weeks and a new
 * person behind. Seeding again puts the demo stores back, so the app looks
 * right afterwards and `pnpm test:db`, which expects a freshly seeded database,
 * can run straight after `pnpm test:e2e`.
 */
export default function globalTeardown() {
  execFileSync("pnpm", ["db:seed"], { stdio: "inherit" });
}
