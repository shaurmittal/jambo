/**
 * Part 2 of the demo seed: employees, pay, availability, time off, shifts,
 * posted weeks and the hourly forecast. The rows themselves are built in
 * src/lib/demo/schedule.ts. This file only puts them in the database.
 *
 * It first clears what the demo stores had, because rows from an earlier day
 * have dates that no longer fit. So anything clicked together in a demo store
 * is gone after a re-run, and the demo is the same every time. It only touches
 * the two demo stores, and never a user.
 */
import { createHash } from "node:crypto";
import type { SupabaseClient } from "@supabase/supabase-js";
import { demoAccounts, demoStores } from "../../src/lib/demo/accounts.ts";
import {
  buildDemoSchedule,
  demoEmployeesOf,
  type DemoStoreFacts,
  type DemoStoreKey,
} from "../../src/lib/demo/schedule.ts";
import type { Database } from "../../src/lib/supabase/database.types.ts";
import { todayInTimeZone } from "../../src/lib/time/calendar-day.ts";

type Db = SupabaseClient<Database>;
type AccountKey = keyof typeof demoAccounts;
/** The user ids of the demo accounts, by email, from part 1. */
type UserIds = ReadonlyMap<string, string>;

const ownerAccounts: Record<DemoStoreKey, AccountKey> = {
  northside: "northsideOwner",
  lakeshore: "lakeshoreOwner",
};

/** Stops the seed with a readable message when a request failed. */
function mustWork(error: { message: string } | null, doing: string) {
  if (!error) return;
  throw new Error(`The seed stopped while ${doing}: ${error.message}`);
}

function userIdOf(account: AccountKey, userIds: UserIds) {
  const { email } = demoAccounts[account];
  const id = userIds.get(email);
  if (!id) throw new Error(`The seed has no user id for ${email}`);
  return id;
}

/**
 * An id worked out from what the row is about, so running the seed again gives
 * the same row the same id. Written as a version 8 UUID, the version set aside
 * for ids that people make up their own rule for.
 */
function idFor(table: string, ...naturalKey: (string | number)[]) {
  const hash = createHash("sha256")
    .update(JSON.stringify([table, ...naturalKey]))
    .digest("hex");
  // The first digit of the fourth group must be 8, 9, a or b.
  const variant = ((parseInt(hash[16], 16) & 3) | 8).toString(16);
  return [
    hash.slice(0, 8),
    hash.slice(8, 12),
    `8${hash.slice(13, 16)}`,
    `${variant}${hash.slice(17, 20)}`,
    hash.slice(20, 32),
  ].join("-");
}

async function readStoreFacts(db: Db, key: DemoStoreKey) {
  const { storeId, name } = demoStores[key];
  const { data, error } = await db
    .from("stores")
    .select(
      "timezone, week_starts_on, store_hours(weekday, opens_at, closes_at, is_closed)",
    )
    .eq("id", storeId)
    .single();
  mustWork(error, `reading the store ${name}`);
  if (!data) throw new Error(`The database returned no store for ${name}`);

  const facts: DemoStoreFacts = {
    storeId,
    timeZone: data.timezone,
    weekStartsOn: data.week_starts_on,
    openingHours: data.store_hours.map((row) => ({
      weekday: row.weekday,
      opensAt: row.opens_at,
      closesAt: row.closes_at,
      isClosed: row.is_closed,
    })),
  };
  return facts;
}

/** Empties one demo store's schedule. The fixed demo employees stay. */
async function clearSchedule(db: Db, key: DemoStoreKey) {
  const { storeId, name } = demoStores[key];
  // Shifts go first: an employee who still has shifts cannot be deleted.
  const tables = [
    "shifts",
    "schedule_weeks",
    "demand_forecast_hourly",
    "time_off",
    "employee_availability",
  ] as const;
  for (const table of tables) {
    const { error } = await db.from(table).delete().eq("store_id", storeId);
    mustWork(error, `clearing ${table} of ${name}`);
  }

  // Their pay goes with them.
  const demoIds = demoEmployeesOf(key).map((employee) => employee.id);
  const others = await db
    .from("employees")
    .delete()
    .eq("store_id", storeId)
    .not("id", "in", `(${demoIds.join(",")})`);
  mustWork(others.error, `removing the added employees of ${name}`);

  // A login can belong to only one employee of a store. If somebody linked one
  // to the wrong person, saving the right link would fail, so undo them all.
  const links = await db
    .from("employees")
    .update({ user_id: null })
    .eq("store_id", storeId)
    .not("user_id", "is", null);
  mustWork(links.error, `clearing the employee logins of ${name}`);
}

async function seedStoreSchedule(db: Db, key: DemoStoreKey, userIds: UserIds) {
  const { storeId, name } = demoStores[key];
  const store = await readStoreFacts(db, key);
  const rows = buildDemoSchedule(key, todayInTimeZone(store.timeZone), store);

  await clearSchedule(db, key);

  const logins = new Map(
    demoEmployeesOf(key).map(({ id, loginAccount }) => [
      id,
      loginAccount && userIdOf(loginAccount, userIds),
    ]),
  );
  const employees = await db.from("employees").upsert(
    rows.employees.map((row) => ({
      ...row,
      user_id: logins.get(row.id) ?? null,
    })),
  );
  mustWork(employees.error, `saving the employees of ${name}`);

  const pay = await db.from("employee_pay").upsert(
    rows.pay.map((row) => ({
      ...row,
      id: idFor("employee_pay", storeId, row.employee_id),
    })),
    { onConflict: "employee_id" },
  );
  mustWork(pay.error, `saving the pay of ${name}`);

  const availability = await db.from("employee_availability").insert(
    rows.availability.map((row) => ({
      ...row,
      id: idFor(
        "employee_availability",
        storeId,
        row.employee_id,
        row.weekday,
        row.available_from,
      ),
    })),
  );
  mustWork(availability.error, `saving the availability of ${name}`);

  const timeOff = await db.from("time_off").insert(
    rows.timeOff.map((row) => ({
      ...row,
      id: idFor("time_off", storeId, row.employee_id, row.starts_on),
    })),
  );
  mustWork(timeOff.error, `saving the time off of ${name}`);

  const shifts = await db.from("shifts").insert(
    rows.shifts.map((row) => ({
      ...row,
      id: idFor("shifts", storeId, row.employee_id, row.starts_at),
    })),
  );
  mustWork(shifts.error, `saving the shifts of ${name}`);

  const weeks = await db.from("schedule_weeks").insert(
    rows.scheduleWeeks.map((row) => ({
      ...row,
      id: idFor("schedule_weeks", storeId, row.week_start_date),
      published_by: userIdOf(ownerAccounts[key], userIds),
    })),
  );
  mustWork(weeks.error, `saving the posted weeks of ${name}`);

  const forecast = rows.forecast.map((row) => ({
    ...row,
    id: idFor("demand_forecast_hourly", storeId, row.hour_start),
  }));
  // Hundreds of rows, so they go in several smaller requests.
  const CHUNK = 500;
  for (let from = 0; from < forecast.length; from += CHUNK) {
    const { error } = await db
      .from("demand_forecast_hourly")
      .insert(forecast.slice(from, from + CHUNK));
    mustWork(error, `saving the forecast of ${name}`);
  }

  return `${rows.employees.length} employees, ${rows.shifts.length} shifts, ${rows.forecast.length} forecast hours`;
}

/** Runs part 2, and returns a line per store for the closing summary. */
export async function seedSchedule(
  db: Db,
  userIds: UserIds,
): Promise<Record<DemoStoreKey, string>> {
  return {
    northside: await seedStoreSchedule(db, "northside", userIds),
    lakeshore: await seedStoreSchedule(db, "lakeshore", userIds),
  };
}
