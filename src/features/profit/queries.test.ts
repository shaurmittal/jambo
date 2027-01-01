import { beforeEach, expect, test, vi } from "vitest";
import { fakeSupabase } from "@/features/schedule/test-support/fake-supabase";
import { requireViewer } from "@/lib/auth/current-store";
import { getAsk } from "../ask/queries";
import { getProfit } from "./queries";

// "server-only" exists inside Next.js and nowhere else.
vi.mock("server-only", () => ({}));
vi.mock("@/lib/auth/current-store", () => ({ requireViewer: vi.fn() }));

function signIn(role: string | null, supabase: { client: object }) {
  vi.mocked(requireViewer).mockResolvedValue({
    supabase: supabase.client,
    membership: role && {
      role,
      store: { id: "store-1", timeZone: "America/New_York", currency: "USD" },
    },
  } as never);
}

beforeEach(() => vi.clearAllMocks());

test.each([
  ["staff", "not_allowed"],
  [null, "no_store"],
])("%s: nothing is asked", async (role, kind) => {
  const supabase = fakeSupabase();
  signIn(role, supabase);
  expect(await getProfit()).toEqual({ kind });
  expect(await getAsk(undefined)).toEqual({ kind });
  // A question in the address is no way around it.
  expect(await getAsk("sales yesterday")).toEqual({ kind });
  expect(supabase.calls).toEqual([]);
});

// Without this, the test above would also pass if the two never read anything.
test.each(["owner", "manager"])("%s: only their own store", async (role) => {
  for (const [read, kind] of [
    [getProfit, "profit"],
    [() => getAsk(undefined), "ask"],
  ] as const) {
    const supabase = fakeSupabase(...Array(12).fill({ data: [] }));
    signIn(role, supabase);
    expect(await read()).toMatchObject({ kind });
    const tables = supabase.calls.filter(({ method }) => method === "from");
    const stores = supabase.calls.filter(({ args }) => args[0] === "store_id");
    expect(tables.length).toBeGreaterThan(0);
    expect(stores.map(({ args }) => args[1])).toEqual(
      tables.map(() => "store-1"),
    );
  }
});
