import { randomUUID } from "node:crypto";
import { createClient } from "@supabase/supabase-js";
import {
  type StaffingSuggestion,
  staffingSuggestionSchema,
} from "@/lib/domain/recommendation-payloads";
import { DEMO_PASSWORD, demoAccounts, demoStores } from "@/lib/demo/accounts";
import { isLocalSupabaseUrl } from "@/lib/demo/local-only";
import { type DemoStoreKey, demoWeeks } from "@/lib/demo/schedule";
import type { Database } from "@/lib/supabase/database.types";
import { addDays, todayInTimeZone } from "@/lib/time/calendar-day";
import { zonedTimeToUtc } from "@/lib/time/zoned";

/**
 * Clients for the database tests. They reach the local API the way a browser
 * does: with the publishable key, so every access rule applies to them. The
 * secret key skips those rules, so the tests must never use it.
 */

/** The code Postgres gives when a request is not allowed. */
export const NOT_ALLOWED = "42501";

/** Someone who is not signed in. */
export function visitor() {
  const url = process.env.NEXT_PUBLIC_SUPABASE_URL;
  const key = process.env.NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY;
  if (!url || !isLocalSupabaseUrl(url)) {
    throw new Error(
      `The database tests only run against the local database. They refused this address: ${url || "(NEXT_PUBLIC_SUPABASE_URL is not set)"}`,
    );
  }
  if (!key) {
    throw new Error("NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY is not set.");
  }
  return createClient<Database>(url, key, {
    auth: { persistSession: false, autoRefreshToken: false },
  });
}

/** One of the demo users, signed in. */
export async function signIn(who: keyof typeof demoAccounts) {
  const { email } = demoAccounts[who];
  const db = visitor();
  const { data, error } = await db.auth.signInWithPassword({
    email,
    password: DEMO_PASSWORD,
  });
  if (error) {
    throw new Error(
      `Could not sign in as ${email} (${error.message}). Run \`pnpm db:reset\` first.`,
    );
  }
  return { db, userId: data.user.id };
}

export type Person = Awaited<ReturnType<typeof signIn>>;

/** The tables of the schedule migration. */
export const scheduleTables = [
  "employees",
  "employee_pay",
  "employee_availability",
  "time_off",
  "shifts",
  "schedule_weeks",
  "demand_forecast_hourly",
] as const;

/**
 * Every schedule row this person can read, with no filter at all, in a fixed
 * order. The API gives at most 1000 rows per request, and the busiest demo
 * table has 737.
 */
export async function scheduleSeenBy({ db }: Person) {
  const [employees, pay, availability, timeOff, shifts, weeks, forecast] =
    await Promise.all([
      db.from("employees").select().order("id"),
      db.from("employee_pay").select().order("id"),
      db.from("employee_availability").select().order("id"),
      db.from("time_off").select().order("id"),
      db.from("shifts").select().order("id"),
      db.from("schedule_weeks").select().order("id"),
      db.from("demand_forecast_hourly").select().order("id"),
    ]);
  for (const { error } of [
    employees,
    pay,
    availability,
    timeOff,
    shifts,
    weeks,
    forecast,
  ]) {
    if (error) throw error;
  }
  return {
    employees: employees.data ?? [],
    employee_pay: pay.data ?? [],
    employee_availability: availability.data ?? [],
    time_off: timeOff.data ?? [],
    shifts: shifts.data ?? [],
    schedule_weeks: weeks.data ?? [],
    demand_forecast_hourly: forecast.data ?? [],
  };
}

export type SeenSchedule = Awaited<ReturnType<typeof scheduleSeenBy>>;

// ---------------------------------------------------------------------------
// Today and recommendations
// ---------------------------------------------------------------------------

/** What the Today page shows. The app only reads these: the seed writes them. */
export const readOnlyTables = [
  "daily_store_metrics",
  "cash_outlook",
  "weather_daily",
  "activity_events",
  "agenda_items",
] as const;

/** What Jambo suggests, what the owner decided, and what came of it. */
export const recommendationTables = [
  "recommendations",
  "recommendation_decisions",
  "actions",
] as const;

/** Every row of those eight tables this person can read, in a fixed order. */
export async function todaySeenBy({ db }: Person) {
  const [
    metrics,
    cash,
    weather,
    activity,
    agenda,
    recommendations,
    decisions,
    actions,
  ] = await Promise.all([
    db.from("daily_store_metrics").select().order("id"),
    db.from("cash_outlook").select().order("id"),
    db.from("weather_daily").select().order("id"),
    db.from("activity_events").select().order("id"),
    db.from("agenda_items").select().order("id"),
    db.from("recommendations").select().order("id"),
    db.from("recommendation_decisions").select().order("id"),
    db.from("actions").select().order("id"),
  ]);
  for (const { error } of [
    metrics,
    cash,
    weather,
    activity,
    agenda,
    recommendations,
    decisions,
    actions,
  ]) {
    if (error) throw error;
  }
  return {
    daily_store_metrics: metrics.data ?? [],
    cash_outlook: cash.data ?? [],
    weather_daily: weather.data ?? [],
    activity_events: activity.data ?? [],
    agenda_items: agenda.data ?? [],
    recommendations: recommendations.data ?? [],
    recommendation_decisions: decisions.data ?? [],
    actions: actions.data ?? [],
  };
}

export type SeenToday = Awaited<ReturnType<typeof todaySeenBy>>;

/**
 * Makes a request that should be blocked, and says which lock stopped it:
 *
 * - "no privilege": nobody who is signed in may do this at all.
 * - "refused by policy": the row this person tried to add breaks a policy.
 * - "zero rows": a policy hides the row, so the request changed nothing.
 *
 * The first two have the same code, 42501. Telling them apart matters: a table
 * with two locks would otherwise look fine with one of them gone. Anything else
 * comes back as it is, so the failed test shows it.
 *
 * Do not add `.select()` to an insert that is given to this. Reading the new
 * row back is a second rule, and it would hide that the first one is broken.
 */
export async function howBlocked(
  attempt: PromiseLike<{
    data: unknown;
    error: { code: string; message: string } | null;
  }>,
) {
  const { data, error } = await attempt;
  if (error) {
    if (error.code === NOT_ALLOWED) {
      if (error.message.startsWith("permission denied for")) {
        return "no privilege";
      }
      if (error.message.includes("violates row-level security policy")) {
        return "refused by policy";
      }
    }
    return error;
  }
  return Array.isArray(data) && data.length === 0
    ? "zero rows"
    : { notBlocked: data };
}

/** How `scripts/seed/tenancy.ts` sets up the two stores. */
const demoTimeZones: Record<DemoStoreKey, string> = {
  northside: "America/New_York",
  lakeshore: "America/Chicago",
};
const WEEK_STARTS_ON = 1; // Monday

/**
 * The first day of a store's week, so many weeks after the demo's "this week".
 * The tests of recommendations use weeks from 200 on. The weeks before that
 * belong to schedule-actions.test.ts and to the browser tests.
 */
export function dayInWeek(store: DemoStoreKey, weeksAhead: number): string {
  const { thisWeekStart } = demoWeeks(
    todayInTimeZone(demoTimeZones[store]),
    WEEK_STARTS_ON,
  );
  return addDays(thisWeekStart, 7 * weeksAhead);
}

/** A time on that day, on the store's own clock. */
export const timeInWeek = (
  store: DemoStoreKey,
  weeksAhead: number,
  time: string,
): string =>
  zonedTimeToUtc(
    dayInWeek(store, weeksAhead),
    time,
    demoTimeZones[store],
  ).toISOString();

/** What the suggested shift costs. This is somebody's pay in another form. */
export const SUGGESTED_COST_CENTS = 7200;

/**
 * A staffing suggestion as the app hands it to `save_staffing_suggestions`: an
 * open shift from noon to 4 PM on the first day of the given week. Its key is
 * new every time, so it never meets one from an earlier run.
 */
export function staffingSuggestion(
  store: DemoStoreKey,
  weeksAhead: number,
  changes: Partial<StaffingSuggestion> = {},
): StaffingSuggestion {
  const startsAt = timeInWeek(store, weeksAhead, "12:00");
  // Checked against the app's own schema, so a test never proves something
  // about a suggestion the app could not make.
  return staffingSuggestionSchema.parse({
    title: "Add a shift (database test)",
    summary: "Add an open shift from 12 to 4 PM.",
    metrics: {
      chip: { text: "1 short, 12 to 4 PM", tone: "warning" },
      costCents: SUGGESTED_COST_CENTS,
      employeeName: null,
      weekPaidMinutesAfter: null,
      maxWeeklyHours: null,
    },
    reasonsFor: ["The forecast is above a normal day."],
    reasonsAgainst: ["It adds $72 of labor."],
    evidence: {
      day: dayInWeek(store, weeksAhead),
      opensAt: "10:00",
      closesAt: "20:00",
      hours: [
        {
          time: "12:00",
          expectedTransactions: 13,
          baselineTransactions: 9,
          needed: 4,
          scheduled: 3,
        },
      ],
      gap: { startTime: "12:00", endTime: "16:00" },
      aboveNormalPct: 38,
    },
    payload: {
      employeeId: null,
      startsAt,
      endsAt: timeInWeek(store, weeksAhead, "16:00"),
      breakMinutes: 0,
    },
    impactCents: SUGGESTED_COST_CENTS,
    confidence: "early",
    forDate: todayInTimeZone(demoTimeZones[store]),
    expiresAt: startsAt,
    dedupeKey: `db-test:${randomUUID()}`,
    generatorVersion: "db-test",
    ...changes,
  });
}

/** Saves one suggestion, which must work, and returns its row. */
export async function addSuggestion(
  { db }: Person,
  store: DemoStoreKey,
  suggestion: StaffingSuggestion,
) {
  const { data, error } = await db.rpc("save_staffing_suggestions", {
    target_store: demoStores[store].storeId,
    new_suggestions: [suggestion],
    filled_suggestions: [],
  });
  if (error) throw error;
  if (data.length !== 1) {
    throw new Error(`Expected 1 new suggestion, got ${data.length}`);
  }
  return data[0];
}

/**
 * Everything about one recommendation that this person can read: the row, its
 * lines in the decision log and its actions, oldest first, and the shifts that
 * came from it. Compare it before and after to prove that nothing changed.
 */
export async function historyOf({ db }: Person, recommendationId: string) {
  const [recommendations, decisions, actions, shifts] = await Promise.all([
    db.from("recommendations").select().eq("id", recommendationId),
    db
      .from("recommendation_decisions")
      .select()
      .eq("recommendation_id", recommendationId)
      .order("decided_at"),
    db
      .from("actions")
      .select()
      .eq("recommendation_id", recommendationId)
      .order("created_at"),
    db.from("shifts").select().eq("recommendation_id", recommendationId),
  ]);
  for (const { error } of [recommendations, decisions, actions, shifts]) {
    if (error) throw error;
  }
  return {
    recommendations: recommendations.data ?? [],
    decisions: decisions.data ?? [],
    actions: actions.data ?? [],
    shifts: shifts.data ?? [],
  };
}

/**
 * Clears up after a test file, as the store's owner: removes the shifts that
 * came from test suggestions, and expires the suggestions still waiting, so
 * they do not show in the app. Decisions and actions stay until the next seed,
 * because nobody can remove those.
 */
export async function tidyUpSuggestions({ db }: Person) {
  const { data, error } = await db
    .from("recommendations")
    .select("id, status")
    .like("dedupe_key", "db-test:%");
  if (error) throw error;
  if (data.length === 0) return;

  const { data: shifts, error: shiftsError } = await db
    .from("shifts")
    .select("id, recommendation_id")
    .not("recommendation_id", "is", null);
  if (shiftsError) throw shiftsError;
  const testIds = new Set(data.map((row) => row.id));
  for (const shift of shifts) {
    if (!testIds.has(shift.recommendation_id ?? "")) continue;
    const removed = await db.from("shifts").delete().eq("id", shift.id);
    if (removed.error) throw removed.error;
  }

  const expired = await db
    .from("recommendations")
    .update({ status: "expired" })
    .like("dedupe_key", "db-test:%")
    .eq("status", "pending");
  if (expired.error) throw expired.error;
}
