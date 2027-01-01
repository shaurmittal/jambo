/**
 * Part 4 of the demo seed: the catalogue and the money. The rows themselves are
 * built in src/lib/demo/catalog.ts. This file only puts them in the database.
 *
 * Like the parts before it, it first clears what the two demo stores had, so
 * requests that were logged in the app are gone after a re-run.
 */
import type { SupabaseClient } from "@supabase/supabase-js";
import { demoStores } from "../../src/lib/demo/accounts.ts";
import { buildDemoCatalog } from "../../src/lib/demo/catalog.ts";
import type { DemoStoreKey } from "../../src/lib/demo/schedule.ts";
import type { Database } from "../../src/lib/supabase/database.types.ts";
import { todayInTimeZone } from "../../src/lib/time/calendar-day.ts";
import { idFor, mustWork } from "./ids.ts";
import { readStoreFacts } from "./schedule.ts";

type Db = SupabaseClient<Database>;

/** In the order they are written. Each row only points at tables before it. */
const tables = [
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

/** Supabase gives at most this many rows for one request. */
const MOST_ROWS = 1000;

async function seedStoreCatalog(db: Db, key: DemoStoreKey, now: Date) {
  const { storeId, name } = demoStores[key];
  const facts = await readStoreFacts(db, key);
  const seedDay = todayInTimeZone(facts.timeZone, now);
  const rows = buildDemoCatalog(key, seedDay, now, facts, idFor);

  // Checked before anything is cleared. A page that reads a longer table would
  // leave rows out without an error.
  for (const table of tables) {
    if (rows[table].length >= MOST_ROWS) {
      throw new Error(`The demo has too many rows for ${table} of ${name}.`);
    }
  }

  for (const table of [...tables].reverse()) {
    const { error } = await db.from(table).delete().eq("store_id", storeId);
    mustWork(error, `clearing ${table} of ${name}`);
  }

  const saving = (table: (typeof tables)[number]) =>
    `saving ${table} of ${name}`;
  const suppliers = await db.from("suppliers").insert(rows.suppliers);
  mustWork(suppliers.error, saving("suppliers"));
  const styles = await db.from("styles").insert(rows.styles);
  mustWork(styles.error, saving("styles"));
  const variants = await db.from("variants").insert(rows.variants);
  mustWork(variants.error, saving("variants"));
  const weekly = await db
    .from("style_weekly_sales")
    .insert(rows.style_weekly_sales);
  mustWork(weekly.error, saving("style_weekly_sales"));
  const requests = await db
    .from("demand_requests")
    .insert(rows.demand_requests);
  mustWork(requests.error, saving("demand_requests"));
  const orders = await db.from("purchase_orders").insert(rows.purchase_orders);
  mustWork(orders.error, saving("purchase_orders"));
  const lines = await db
    .from("purchase_order_lines")
    .insert(rows.purchase_order_lines);
  mustWork(lines.error, saving("purchase_order_lines"));
  const bills = await db.from("bills").insert(rows.bills);
  mustWork(bills.error, saving("bills"));
  const expenses = await db.from("expenses").insert(rows.expenses);
  mustWork(expenses.error, saving("expenses"));

  const count = (length: number, word: string) =>
    `${length} ${word}${length === 1 ? "" : "s"}`;
  return [
    count(rows.styles.length, "style"),
    count(rows.demand_requests.length, "request"),
    count(rows.purchase_orders.length, "order"),
    count(rows.bills.length, "bill"),
  ].join(", ");
}

/**
 * Runs part 4, and returns a line per store for the closing summary. `now` must
 * be the moment part 3 was given: one request is also an event on Today.
 */
export async function seedCatalog(
  db: Db,
  now: Date,
): Promise<Record<DemoStoreKey, string>> {
  return {
    northside: await seedStoreCatalog(db, "northside", now),
    lakeshore: await seedStoreCatalog(db, "lakeshore", now),
  };
}
