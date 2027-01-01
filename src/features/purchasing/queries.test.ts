import { beforeEach, expect, test, vi } from "vitest";
import { fakeSupabase } from "@/features/schedule/test-support/fake-supabase";
import { requireViewer } from "@/lib/auth/current-store";
import { getSuppliers } from "../suppliers/queries";
import { getPurchasing } from "./queries";

// "server-only" exists inside Next.js and nowhere else.
vi.mock("server-only", () => ({}));
vi.mock("@/lib/auth/current-store", () => ({ requireViewer: vi.fn() }));

const orderRow = (number: string, supplier: { id: string; name: string }) => ({
  id: number,
  number,
  status: "sent",
  ordered_on: "2026-12-20",
  expected_on: "2027-01-05",
  received_on: null,
  supplier,
  lines: [
    {
      size: "9",
      quantity: 3,
      received_quantity: 0,
      unit_cost_cents: 70_00,
      style: { name: "Ghost 16", category: "running" },
    },
  ],
});
const nike = { id: "nike", name: "Nike" };
const brooks = { id: "brooks", name: "Brooks" };

function signIn(role: string | null, supabase: { client: object }) {
  vi.mocked(requireViewer).mockResolvedValue({
    supabase: supabase.client,
    membership: role && {
      role,
      store: { id: "store-1", timeZone: "America/New_York", currency: "USD" },
    },
  } as never);
}

/** In the order the requests go out: pending, orders, suppliers, approved. */
const answers = () => [
  { data: [] },
  { data: [orderRow("PO-1", nike), orderRow("PO-2", brooks)] },
  { data: [brooks, nike] },
  { data: [] },
];

beforeEach(() => vi.clearAllMocks());

test.each([
  ["staff", "not_allowed"],
  [null, "no_store"],
])("%s: nothing is asked", async (role, kind) => {
  const supabase = fakeSupabase();
  signIn(role, supabase);
  expect(await getPurchasing(undefined)).toEqual({ kind });
  expect(await getSuppliers()).toEqual({ kind });
  expect(supabase.calls).toEqual([]);
});

test("the supplier in the address narrows the orders", async () => {
  const supabase = fakeSupabase(...answers());
  signIn("manager", supabase);
  expect(await getPurchasing("brooks")).toMatchObject({
    kind: "purchasing",
    supplier: brooks,
    suppliers: [brooks, nike],
    orders: [{ number: "PO-2", supplier: "Brooks" }],
  });
  const stores = supabase.calls.filter(({ args }) => args[0] === "store_id");
  expect(stores.map(({ args }) => args[1])).toEqual(Array(4).fill("store-1"));
});

test.each(["someone else's", ["nike", "brooks"], undefined])(
  "%s in the address is no filter",
  async (param) => {
    signIn("owner", fakeSupabase(...answers()));
    const result = await getPurchasing(param);
    expect(result).toMatchObject({ supplier: null });
    expect(result.kind === "purchasing" && result.orders).toHaveLength(2);
  },
);
