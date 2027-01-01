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
import { readWeekInput } from "../../src/features/schedule/read-week.ts";
import {
  calibrationFor,
  isCalibrating,
} from "../../src/features/shell/calibration.ts";
import type { CurrentStore } from "../../src/lib/auth/current-store.ts";
import {
  parseRecommendationContent,
  reasonsSchema,
} from "../../src/lib/domain/recommendation-payloads.ts";
import { demoStores } from "../../src/lib/demo/accounts.ts";
import { suggestShifts } from "../../src/lib/domain/suggest-shifts.ts";
import { demoWeeks, type DemoStoreKey } from "../../src/lib/demo/schedule.ts";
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

  // Only Northside: its week has the planned shortage. Lakeshore is there for
  // the tests, which count on what it has.
  const staffing =
    key === "northside" ? await suggestStaffing(db, storeId, now) : 0;

  const suggestions = rows.recommendations.length + staffing;
  const events = rows.activity.length;
  return `${rows.dailyMetrics.length} days of sales, ${suggestions} recommendation${suggestions === 1 ? "" : "s"}, ${events} activity event${events === 1 ? "" : "s"}`;
}

/**
 * Northside's third recommendation, "Add Sam on Saturday, 12 to 4 PM". It is
 * never typed in as a demo row: this runs the real staffing rule on the week
 * part 2 wrote, read the same way the Schedule page reads it, and saves the
 * answer the same way Check coverage does.
 */
async function suggestStaffing(db: Db, storeId: string, now: Date) {
  const store = await readStore(db, storeId);
  const today = todayInTimeZone(store.timeZone, now);
  const { thisWeekStart } = demoWeeks(today, store.weekStartsOn);
  // The owner's view, because the cost of the shift is part of it.
  const week = await readWeekInput(
    { supabase: db, role: "owner", store },
    thisWeekStart,
    today,
  );
  const calibration = calibrationFor({
    startedOn: store.calibrationStartedOn,
    timeZone: store.timeZone,
    now,
  });
  const { suggestions } = suggestShifts({
    week,
    now,
    currency: store.currency,
    isDemo: store.isDemo,
    isCalibrating: !calibration || isCalibrating(calibration),
    existing: [], // They were just cleared.
  });

  const saved = await db.rpc("save_staffing_suggestions", {
    target_store: storeId,
    new_suggestions: suggestions,
    filled_suggestions: [],
  });
  mustWork(saved.error, "saving the staffing suggestions");

  // The database made up the ids. Give them the ones they always have, so that
  // running the seed again gives the same rows. Nothing points at them yet.
  for (const { id, dedupe_key } of saved.data ?? []) {
    const { error } = await db
      .from("recommendations")
      .update({ id: idFor("recommendations", storeId, dedupe_key) })
      .eq("id", id);
    mustWork(error, "giving a staffing suggestion its id");
  }
  return saved.data?.length ?? 0;
}

/** The store as the app knows it (`CurrentStore`). */
async function readStore(db: Db, storeId: string): Promise<CurrentStore> {
  const { data, error } = await db
    .from("stores")
    .select()
    .eq("id", storeId)
    .single();
  mustWork(error, "reading the store for the staffing rule");
  if (!data) throw new Error("The database returned no store");
  return {
    id: data.id,
    name: data.name,
    label: data.label,
    timeZone: data.timezone,
    currency: data.currency,
    weekStartsOn: data.week_starts_on,
    isDemo: data.is_demo,
    calibrationStartedOn: data.calibration_started_on,
    laborTargetPct: data.labor_target_pct,
    minStaffOnFloor: data.min_staff_on_floor,
    transactionsPerStaffHour: data.transactions_per_staff_hour,
    overtimeWeeklyHours: data.overtime_weekly_hours,
    minRestHours: data.min_rest_hours,
  };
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
