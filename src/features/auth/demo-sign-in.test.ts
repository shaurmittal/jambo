import { afterEach, expect, test, vi } from "vitest";
import { isDemoSignInAvailable } from "./demo-sign-in";

const LOCAL = "http://127.0.0.1:54321";
const HOSTED = "https://abcdefgh.supabase.co";

afterEach(() => vi.unstubAllEnvs());

test.each([
  { mode: "development", url: LOCAL, available: true },
  { mode: "production", url: LOCAL, available: false },
  { mode: "development", url: HOSTED, available: false },
  { mode: "production", url: HOSTED, available: false },
])("$mode with $url: $available", ({ mode, url, available }) => {
  vi.stubEnv("NODE_ENV", mode);
  vi.stubEnv("NEXT_PUBLIC_SUPABASE_URL", url);
  expect(isDemoSignInAvailable()).toBe(available);
});
