import { execFileSync } from "node:child_process";
import { randomUUID } from "node:crypto";
import { afterAll, beforeAll, describe, expect, test } from "vitest";
import { demoStores } from "@/lib/demo/accounts";
import type { Database } from "@/lib/supabase/database.types";
import {
  howBlocked,
  NOT_ALLOWED,
  type Person,
  signIn,
  visitor,
} from "./clients";

// Proves who can read the catalogue and the money behind it, and that nobody
// can write any of it through the API, except an owner or a manager who logs a
// demand request in their own store.
//
// The demo has no manager account, so managers are not tested on their own:
// every policy here asks for "owner or manager" in the same way.
//
// The requests this file logs are dated now, by the database, and cannot be
// removed through the app. So it seeds again at the end: only the seed can clear
// them, and it is the only code that may use the secret key.

const northside = demoStores.northside.storeId;
const lakeshore = demoStores.lakeshore.storeId;

type Tables = Database["public"]["Tables"];
const catalogueTables = [
  "suppliers",
  "styles",
  "variants",
  "style_weekly_sales",
  "demand_requests",
  "purchase_orders",
  "purchase_order_lines",
  "bills",
  "expenses",
] as const;
type CatalogueTable = (typeof catalogueTables)[number];

const SEED_TIMEOUT_MS = 60_000;
const LONG_AGO = "2001-01-01T12:00:00.000Z";
/** The duplicate a retry or a second press gives. */
const ALREADY_THERE = "23505";
const BROKEN_LINK = "23503";
const BROKEN_CHECK = "23514";

let maya: Person; // Owner of Northside Shoes.
let noor: Person; // Owner of Lakeshore Outfitters.
let theo: Person; // Staff at Lakeshore Outfitters.

beforeAll(async () => {
  maya = await signIn("northsideOwner");
  noor = await signIn("lakeshoreOwner");
  theo = await signIn("lakeshoreStaff");
});

afterAll(async () => {
  for (const person of [maya, noor, theo]) {
    await person?.db.auth.signOut({ scope: "local" });
  }
  execFileSync("pnpm", ["db:seed"], { stdio: "pipe" });
}, SEED_TIMEOUT_MS);

/** Every row of one table this person can read, with no filter at all. */
async function seenBy({ db }: Person, table: CatalogueTable) {
  const { data, error } = await db.from(table).select().order("id");
  if (error) throw error;
  return data;
}

/** A request as the form on the Missed demand page sends it. */
const request = (
  changes: Partial<Tables["demand_requests"]["Insert"]> = {},
): Tables["demand_requests"]["Insert"] => ({
  id: randomUUID(),
  store_id: northside,
  style_id: null,
  style_name: "Something (database test)",
  size: "9",
  outcome: "left",
  bought_instead: null,
  value_cents: 10_000,
  ...changes,
});

async function findRequest({ db }: Person, id: string | undefined) {
  const { data, error } = await db
    .from("demand_requests")
    .select()
    .eq("id", id ?? "");
  if (error) throw error;
  return data;
}

describe.each(catalogueTables)("%s", (table) => {
  test("each owner sees only their own store's rows", async () => {
    for (const [owner, storeId] of [
      [maya, northside],
      [noor, lakeshore],
    ] as const) {
      const rows = await seenBy(owner, table);
      expect(rows.length).toBeGreaterThan(0);
      // The API cuts an answer off at 1000 rows without saying so.
      expect(rows.length).toBeLessThan(1000);
      expect([...new Set(rows.map((row) => row.store_id))]).toEqual([storeId]);
    }
  });

  test("an owner gets nothing when asking for the other store's rows", async () => {
    for (const [owner, stranger, storeId] of [
      [maya, noor, northside],
      [noor, maya, lakeshore],
    ] as const) {
      const [{ id }] = await seenBy(owner, table);
      for (const { data, error } of await Promise.all([
        stranger.db.from(table).select().eq("id", id),
        stranger.db.from(table).select().eq("store_id", storeId),
      ])) {
        expect(error).toBeNull();
        expect(data).toEqual([]);
      }
    }
  });

  test("staff see nothing, and a visitor is refused", async () => {
    expect(await seenBy(theo, table)).toEqual([]);
    const { data, error } = await visitor().from(table).select();
    expect(error?.code).toBe(NOT_ALLOWED);
    expect(data).toBeNull();
  });

  test("nobody can change or delete a row", async () => {
    for (const [owner, people] of [
      [maya, [maya, noor]],
      [noor, [noor, maya, theo]],
    ] as const) {
      const before = await seenBy(owner, table);
      const { id, store_id } = before[0];
      for (const { db } of people) {
        // Writing the store it already has changes nothing if it gets through.
        expect(
          await howBlocked(
            db.from(table).update({ store_id }).eq("id", id).select("id"),
          ),
        ).toBe("no privilege");
        expect(
          await howBlocked(db.from(table).delete().eq("id", id).select("id")),
        ).toBe("no privilege");
      }
      expect(await seenBy(owner, table)).toEqual(before);
    }
  });
});

describe("adding rows", () => {
  test("nobody can add to any table but demand_requests", async () => {
    for (const [owner, people] of [
      [maya, [maya, noor]],
      [noor, [noor, maya, theo]],
    ] as const) {
      const first = async <Table extends CatalogueTable>(table: Table) => {
        const { data, error } = await owner.db
          .from(table)
          .select()
          .limit(1)
          .single();
        if (error) throw error;
        return data;
      };
      // A copy of a real row has an id that is taken. So if a rule ever let it
      // through, it would stop on "duplicate" and add nothing.
      const supplier = await first("suppliers");
      const style = await first("styles");
      const variant = await first("variants");
      const week = await first("style_weekly_sales");
      const order = await first("purchase_orders");
      const line = await first("purchase_order_lines");
      const bill = await first("bills");
      const expense = await first("expenses");
      for (const { db } of people) {
        for (const attempt of [
          db.from("suppliers").insert(supplier as Tables["suppliers"]["Row"]),
          db.from("styles").insert(style as Tables["styles"]["Row"]),
          db.from("variants").insert(variant as Tables["variants"]["Row"]),
          db
            .from("style_weekly_sales")
            .insert(week as Tables["style_weekly_sales"]["Row"]),
          db
            .from("purchase_orders")
            .insert(order as Tables["purchase_orders"]["Row"]),
          db
            .from("purchase_order_lines")
            .insert(line as Tables["purchase_order_lines"]["Row"]),
          db.from("bills").insert(bill as Tables["bills"]["Row"]),
          db.from("expenses").insert(expense as Tables["expenses"]["Row"]),
        ]) {
          expect(await howBlocked(attempt)).toBe("no privilege");
        }
      }
    }
  });

  test("an owner can log a request in their own store, and only once", async () => {
    const mine = request({
      outcome: "bought_other",
      bought_instead: "Adidas Samba OG",
    });
    expect(
      (await maya.db.from("demand_requests").insert(mine)).error,
    ).toBeNull();
    const [saved] = await findRequest(maya, mine.id);
    expect([saved]).toMatchObject([
      {
        store_id: northside,
        outcome: "bought_other",
        bought_instead: "Adidas Samba OG",
        // From her own profile, "Maya Okonkwo".
        logged_by_name: "Maya",
      },
    ]);
    // The database's own moment, the same one as when it got the row.
    expect(saved.requested_at).toBe(saved.created_at);
    expect(await findRequest(noor, mine.id)).toEqual([]);

    // The same one again, as when the button is pressed twice.
    const again = await maya.db.from("demand_requests").insert(mine);
    expect(again.error?.code).toBe(ALREADY_THERE);
    expect(await findRequest(maya, mine.id)).toHaveLength(1);

    // It can not be changed or removed, by the owner who logged it either.
    for (const attempt of [
      maya.db
        .from("demand_requests")
        .update({ value_cents: 1 })
        .eq("id", mine.id ?? "")
        .select("id"),
      maya.db
        .from("demand_requests")
        .delete()
        .eq("id", mine.id ?? "")
        .select("id"),
    ]) {
      expect(await howBlocked(attempt)).toBe("no privilege");
    }
  });

  test("another store's owner, staff and a visitor cannot log one", async () => {
    const intoNorthside = request();
    expect(
      await howBlocked(noor.db.from("demand_requests").insert(intoNorthside)),
    ).toBe("refused by policy");
    expect(
      await howBlocked(visitor().from("demand_requests").insert(intoNorthside)),
    ).toBe("no privilege");
    expect(await findRequest(maya, intoNorthside.id)).toEqual([]);

    const byStaff = request({ store_id: lakeshore });
    expect(
      await howBlocked(theo.db.from("demand_requests").insert(byStaff)),
    ).toBe("refused by policy");
    expect(await findRequest(noor, byStaff.id)).toEqual([]);
  });

  test("a request cannot point at another store's style", async () => {
    const [theirs] = await seenBy(noor, "styles");
    const { error } = await maya.db
      .from("demand_requests")
      .insert(request({ style_id: theirs.id }));
    expect(error?.code).toBe(BROKEN_LINK);
  });

  test("the words of a request must make sense", async () => {
    for (const wrong of [
      request({ style_name: "  " }),
      request({ value_cents: -1 }),
      // They left, so they bought nothing.
      request({ outcome: "left", bought_instead: "Adidas Samba OG" }),
    ]) {
      const { error } = await maya.db.from("demand_requests").insert(wrong);
      expect(error?.code).toBe(BROKEN_CHECK);
    }
  });

  test("nobody can choose when it was asked, or who wrote it down", async () => {
    for (const made of [
      { requested_at: LONG_AGO },
      { requested_at: new Date().toISOString() },
      { logged_by_name: "Priya" },
      { created_at: LONG_AGO },
    ]) {
      const wanted = request(made);
      expect(
        await howBlocked(maya.db.from("demand_requests").insert(wanted)),
      ).toBe("no privilege");
      expect(await findRequest(maya, wanted.id)).toEqual([]);
    }
  });
});
