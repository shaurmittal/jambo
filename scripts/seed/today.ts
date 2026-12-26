/**
 * Part 3 of the demo seed: what the Today page shows. The rows themselves are
 * built in src/lib/demo/today.ts. This file only puts them in the database.
 *
 * Like part 2, it first clears what the demo stores had, including what was
 * approved or skipped there. The decision log can never be cleared for a real
 * store: a database trigger allows it only where `is_demo` is true.
 *
 * It must run after part 2. That part deletes every shift, and a shift that
 * came from a recommendation would stop the recommendation from being deleted.
 */
import type { SupabaseClient } from "@supabase/supabase-js";
import {
  parseRecommendationContent,
  reasonsSchema,
} from "../../src/lib/domain/recommendation-payloads.ts";
import { demoStores } from "../../src/lib/demo/accounts.ts";
import type { DemoStoreKey } from "../../src/lib/demo/schedule.ts";
import { buildDemoToday } from "../../src/lib/demo/today.ts";
import type { Database } from "../../src/lib/supabase/database.types.ts";
import { todayInTimeZone } from "../../src/lib/time/calendar-day.ts";
import { idFor, mustWork } from "./ids.ts";

type Db = SupabaseClient<Database>;

/** Empties one demo store's Today page. */
async function clearToday(db: Db, key: DemoStoreKey) {
  const { storeId, name } = demoStores[key];
  // The first three in this order: an action points at a decision, and a
  // decision points at a recommendation.
  const tables = [
    "actions",
    "recommendation_decisions",
    "recommendations",
    "activity_events",
    "agenda_items",
    "daily_store_metrics",
    "cash_outlook",
    "weather_daily",
  ] as const;
  for (const table of tables) {
    const { error } = await db.from(table).delete().eq("store_id", storeId);
    mustWork(error, `clearing ${table} of ${name}`);
  }
}

async function seedStoreToday(db: Db, key: DemoStoreKey, now: Date) {
  const { storeId, name } = demoStores[key];
  const store = await db
    .from("stores")
    .select("timezone")
    .eq("id", storeId)
    .single();
  mustWork(store.error, `reading the store ${name}`);
  if (!store.data) {
    throw new Error(`The database returned no store for ${name}`);
  }

  const timeZone = store.data.timezone;
  const seedDay = todayInTimeZone(timeZone, now);
  const rows = buildDemoToday(key, seedDay, now, { storeId, timeZone });

  // The database cannot check what is inside the JSON columns, so check it
  // here, before anything is cleared.
  for (const row of rows.recommendations) {
    const fits =
      parseRecommendationContent(row) !== null &&
      reasonsSchema.safeParse(row.reasons_for).success &&
      reasonsSchema.safeParse(row.reasons_against).success;
    if (!fits) {
      throw new Error(
        `The demo recommendation "${row.title}" does not fit its shape in src/lib/domain/recommendation-payloads.ts.`,
      );
    }
  }

  await clearToday(db, key);

  const metrics = await db.from("daily_store_metrics").insert(
    rows.dailyMetrics.map((row) => ({
      ...row,
      id: idFor("daily_store_metrics", storeId, row.business_date),
    })),
  );
  mustWork(metrics.error, `saving the daily metrics of ${name}`);

  const cash = await db.from("cash_outlook").insert(
    rows.cashOutlook.map((row) => ({
      ...row,
      id: idFor("cash_outlook", storeId, row.as_of_date),
    })),
  );
  mustWork(cash.error, `saving the cash outlook of ${name}`);

  const weather = await db.from("weather_daily").insert(
    rows.weather.map((row) => ({
      ...row,
      id: idFor("weather_daily", storeId, row.forecast_date),
    })),
  );
  mustWork(weather.error, `saving the weather of ${name}`);

  const recommendations = await db.from("recommendations").insert(
    rows.recommendations.map((row) => ({
      ...row,
      id: idFor("recommendations", storeId, row.dedupe_key),
    })),
  );
  mustWork(recommendations.error, `saving the recommendations of ${name}`);

  const activity = await db.from("activity_events").insert(
    rows.activity.map((row) => ({
      ...row,
      // Not `occurred_at`: it moves with the clock, and the id must not.
      id: idFor(
        "activity_events",
        storeId,
        seedDay,
        row.kind,
        row.actor_name,
        row.verb,
      ),
    })),
  );
  mustWork(activity.error, `saving the activity of ${name}`);

  const agenda = await db.from("agenda_items").insert(
    rows.agenda.map((row) => ({
      ...row,
      id: idFor("agenda_items", storeId, row.kind, row.due_on),
    })),
  );
  mustWork(agenda.error, `saving the agenda of ${name}`);

  // THE STAFFING RULE GOES HERE (M5). It adds Northside's third
  // recommendation, "Add Sam on Saturday, 12 to 4 PM", by running the real
  // rule on the schedule part 2 wrote. It is never typed in as a demo row.

  const suggestions = rows.recommendations.length;
  const events = rows.activity.length;
  return `${rows.dailyMetrics.length} days of sales, ${suggestions} recommendation${suggestions === 1 ? "" : "s"}, ${events} activity event${events === 1 ? "" : "s"}`;
}

/** Runs part 3, and returns a line per store for the closing summary. */
export async function seedToday(
  db: Db,
  now: Date,
): Promise<Record<DemoStoreKey, string>> {
  return {
    northside: await seedStoreToday(db, "northside", now),
    lakeshore: await seedStoreToday(db, "lakeshore", now),
  };
}
