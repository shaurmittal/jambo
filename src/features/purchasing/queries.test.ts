import { beforeEach, expect, test, vi } from "vitest";
import { fakeSupabase } from "@/features/schedule/test-support/fake-supabase";
import { requireViewer } from "@/lib/auth/current-store";
import { getSuppliers } from "../suppliers/queries";
import { getPurchasing } from "./queries";

// "server-only" exists inside Next.js and nowhere else.
vi.mock("server-only", () => ({}));
vi.mock("@/lib/auth/current-store", () => ({ requireViewer: vi.fn() }));

/** What Supabase leaves out without a word. */
const MAX_ROWS = 1000;

type Call = { table: string; method: string; args: unknown[] };

/**
 * Each table with its rows. Like Supabase it gives at most 1,000 in one answer,
 * or the part that `range` asks for. It does not sort or filter.
 */
function tables(rows: Record<string, unknown[]>) {
  const calls: Call[] = [];
  const query = (table: string) => {
    let [from, to] = [0, MAX_ROWS - 1];
    const chain: object = new Proxy(
      {},
      {
        get: (_, method: string) => {
          if (method === "then") {
            const data = (rows[table] ?? [])
              .slice(from, to + 1)
              .slice(0, MAX_ROWS);
            return (done: (answer: unknown) => void) =>
              done({ data, error: null });
          }
          return (...args: unknown[]) => {
            calls.push({ table, method, args });
            if (method === "range") [from, to] = args as [number, number];
            return chain;
          };
        },
      },
    );
    return chain;
  };
  return { client: { from: query }, calls };
}

const nike = { id: "nike", name: "Nike" };
const brooks = { id: "brooks", name: "Brooks" };

const orderRow = (number: string, supplier = nike) => ({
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
const approvedRow = (id: string) => ({
  id,
  kind: "reorder" as const,
  for_date: "2027-01-02",
  actions: [
    {
      status: "needs_connection",
      created_at: "2027-01-02T15:00:00Z",
      decision: {
        decision: "approved",
        decided_at: "2027-01-02T15:00:00Z",
        final_payload: {
          style: "Pegasus",
          supplier: "Nike",
          unitCostCents: 70_00,
          sizes: [{ size: "9", quantity: 1 }],
          arrivesOn: "2027-01-16",
        },
      },
    },
  ],
});

function signIn(role: string | null, client: object) {
  vi.mocked(requireViewer).mockResolvedValue({
    supabase: client,
    membership: role && {
      role,
      store: { id: "store-1", timeZone: "America/New_York", currency: "USD" },
    },
  } as never);
}

const twoOrders = {
  suppliers: [brooks, nike],
  purchase_orders: [orderRow("PO-1"), orderRow("PO-2", brooks)],
};
const many = <Row>(row: (id: string) => Row) =>
  Array.from({ length: MAX_ROWS + 1 }, (_, at) => row(`${at}`));

/** Lists without an order that settles ties. They can lose or repeat rows. */
function looseLists(calls: Call[]) {
  return [...new Set(calls.map(({ table }) => table))].filter((table) => {
    const orders = calls.filter(
      (call) => call.table === table && call.method === "order",
    );
    return orders.at(-1)?.args[0] !== "id";
  });
}

beforeEach(() => vi.clearAllMocks());

test.each([
  ["staff", "not_allowed"],
  [null, "no_store"],
])("%s: nothing is asked", async (role, kind) => {
  const supabase = fakeSupabase();
  signIn(role, supabase.client);
  expect(await getPurchasing(undefined)).toEqual({ kind });
  expect(await getSuppliers()).toEqual({ kind });
  expect(supabase.calls).toEqual([]);
});

test("the supplier in the address narrows the orders", async () => {
  const supabase = tables(twoOrders);
  signIn("manager", supabase.client);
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
    signIn("owner", tables(twoOrders).client);
    const result = await getPurchasing(param);
    expect(result).toMatchObject({ supplier: null });
    expect(result.kind === "purchasing" && result.orders).toHaveLength(2);
  },
);

test("Purchasing has every row when there are more than one answer holds", async () => {
  // Pending and approved suggestions are one table, so this one is on its own.
  const rows = {
    suppliers: many((id) => ({ id, name: id })),
    purchase_orders: many((id) => orderRow(id)),
  };
  const supabase = tables(rows);
  signIn("owner", supabase.client);
  const result = await getPurchasing(undefined);
  if (result.kind !== "purchasing") throw new Error(result.kind);
  expect(result.suppliers).toHaveLength(MAX_ROWS + 1);
  expect(result.orders).toHaveLength(MAX_ROWS + 1);
  expect(looseLists(supabase.calls)).toEqual([]);
});

test("so has the list of approved reorders", async () => {
  vi.spyOn(console, "error").mockImplementation(() => {});
  signIn(
    "owner",
    tables({ recommendations: many((id) => approvedRow(id)) }).client,
  );
  const result = await getPurchasing(undefined);
  expect(result.kind === "purchasing" && result.approved).toHaveLength(
    MAX_ROWS + 1,
  );
  vi.restoreAllMocks();
});

test("Suppliers has every supplier, order and bill", async () => {
  const supabase = tables({
    suppliers: many((id) => ({ id, name: id })),
    purchase_orders: many((id) => orderRow(id)),
    bills: many((id) => ({ id, amount_cents: 1, paid_on: null, order: null })),
  });
  signIn("owner", supabase.client);
  const result = await getSuppliers();
  if (result.kind !== "suppliers") throw new Error(result.kind);
  expect(result.suppliers).toHaveLength(MAX_ROWS + 1);
  expect(result.orders).toHaveLength(MAX_ROWS + 1);
  expect(result.bills).toHaveLength(MAX_ROWS + 1);
  expect(looseLists(supabase.calls)).toEqual([]);
});
