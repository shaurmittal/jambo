import { randomUUID } from "node:crypto";
import { afterAll, beforeAll, describe, expect, test } from "vitest";
import { demoStores } from "@/lib/demo/accounts";
import {
  buildDemoSchedule,
  demoEmployees,
  demoEmployeesOf,
  demoWeeks,
} from "@/lib/demo/schedule";
import { todayInTimeZone } from "@/lib/time/calendar-day";
import { zonedTimeToUtc } from "@/lib/time/zoned";
import {
  NOT_ALLOWED,
  type Person,
  scheduleSeenBy,
  scheduleTables,
  type SeenSchedule,
  signIn,
  visitor,
} from "./clients";

// Proves the access rules and the constraints of the schedule migration.
// Counts and ids are exact on purpose: a rule that is even slightly too loose
// must fail a test here.
//
// A blocked write shows up in one of two ways:
// - An error with the code NOT_ALLOWED. Every blocked insert does this, and so
//   does an update or delete that nobody may do on that table.
// - For an update or delete that owners may do: no error, and zero rows
//   changed. The database acts as if the row does not exist.

/** The other codes Postgres gives when a rule of a table is broken. */
const OVERLAPS = "23P01";
const BREAKS_A_CHECK = "23514";
const NO_SUCH_LINKED_ROW = "23503";

const northside = demoStores.northside;
const lakeshore = demoStores.lakeshore;
const NEW_YORK = "America/New_York";

let maya: Person; // Owner of Northside Shoes.
let noor: Person; // Owner of Lakeshore Outfitters.
let theo: Person; // Staff at Lakeshore Outfitters.

beforeAll(async () => {
  maya = await signIn("northsideOwner");
  noor = await signIn("lakeshoreOwner");
  theo = await signIn("lakeshoreStaff");
});

afterAll(async () => {
  // "local" ends only the sessions made here. The default would also sign the
  // demo users out of any browser they are using.
  for (const person of [maya, noor, theo]) {
    await person?.db.auth.signOut({ scope: "local" });
  }
});

const countsOf = (seen: SeenSchedule) =>
  Object.fromEntries(
    scheduleTables.map((table) => [table, seen[table].length]),
  );

const storesIn = (seen: SeenSchedule) => [
  ...new Set(
    scheduleTables.flatMap((table) => seen[table].map((row) => row.store_id)),
  ),
];

const idsOf = (rows: { id: string }[]) => rows.map((row) => row.id).sort();

const LAKESHORE_COUNTS = {
  employees: 2,
  employee_pay: 2,
  employee_availability: 11,
  time_off: 1,
  shifts: 7,
  schedule_weeks: 1,
  demand_forecast_hourly: 649,
};

// ---------------------------------------------------------------------------
// Attempts to write, one per table. Requests are sent when they are awaited.
// ---------------------------------------------------------------------------

/**
 * Adds a copy of a real row of each table. The copies have ids that are already
 * taken, so if an access rule ever let one through, it would stop on
 * "duplicate" instead and add nothing.
 */
const attemptsToAdd = ({ db }: Person, seen: SeenSchedule) => ({
  employees: db.from("employees").insert(seen.employees[0]),
  employee_pay: db.from("employee_pay").insert(seen.employee_pay[0]),
  employee_availability: db
    .from("employee_availability")
    .insert(seen.employee_availability[0]),
  time_off: db.from("time_off").insert(seen.time_off[0]),
  shifts: db.from("shifts").insert(seen.shifts[0]),
  schedule_weeks: db.from("schedule_weeks").insert(seen.schedule_weeks[0]),
  demand_forecast_hourly: db
    .from("demand_forecast_hourly")
    .insert(seen.demand_forecast_hourly[0]),
});

/** Changes every row of a store, in each table. */
const attemptsToChange = ({ db }: Person, storeId: string) => ({
  employees: db
    .from("employees")
    .update({ role_title: "Changed" })
    .eq("store_id", storeId)
    .select("id"),
  employee_pay: db
    .from("employee_pay")
    .update({ hourly_rate_cents: 1 })
    .eq("store_id", storeId)
    .select("id"),
  employee_availability: db
    .from("employee_availability")
    .update({ available_to: "23:00:00" })
    .eq("store_id", storeId)
    .select("id"),
  time_off: db
    .from("time_off")
    .update({ reason: "Changed" })
    .eq("store_id", storeId)
    .select("id"),
  shifts: db
    .from("shifts")
    .update({ note: "Changed" })
    .eq("store_id", storeId)
    .select("id"),
  schedule_weeks: db
    .from("schedule_weeks")
    .update({ removed_since_published: 9 })
    .eq("store_id", storeId)
    .select("id"),
  demand_forecast_hourly: db
    .from("demand_forecast_hourly")
    .update({ expected_transactions: 1 })
    .eq("store_id", storeId)
    .select("id"),
});

/** Deletes every row of a store, in each table. */
const attemptsToDelete = ({ db }: Person, storeId: string) => ({
  employees: db.from("employees").delete().eq("store_id", storeId).select("id"),
  employee_pay: db
    .from("employee_pay")
    .delete()
    .eq("store_id", storeId)
    .select("id"),
  employee_availability: db
    .from("employee_availability")
    .delete()
    .eq("store_id", storeId)
    .select("id"),
  time_off: db.from("time_off").delete().eq("store_id", storeId).select("id"),
  shifts: db.from("shifts").delete().eq("store_id", storeId).select("id"),
  schedule_weeks: db
    .from("schedule_weeks")
    .delete()
    .eq("store_id", storeId)
    .select("id"),
  demand_forecast_hourly: db
    .from("demand_forecast_hourly")
    .delete()
    .eq("store_id", storeId)
    .select("id"),
});

type Attempt = PromiseLike<{
  data: unknown;
  error: { code: string } | null;
}>;
type Outcome = "refused" | "zero rows";

/** Makes the attempts one by one, and says how each of them was blocked. */
async function outcomesOf(attempts: Record<string, Attempt>) {
  const outcomes: Record<string, unknown> = {};
  for (const [name, attempt] of Object.entries(attempts)) {
    const { data, error } = await attempt;
    if (error) {
      outcomes[name] = error.code === NOT_ALLOWED ? "refused" : error;
    } else {
      const changedNothing = Array.isArray(data) && data.length === 0;
      outcomes[name] = changedNothing ? "zero rows" : { notBlocked: data };
    }
  }
  return outcomes;
}

const everyTable = (outcome: Outcome) =>
  Object.fromEntries(scheduleTables.map((table) => [table, outcome]));

// How a person who may not change a store is stopped. Nobody at all may write
// the forecast, so there the whole request is refused.
const CHANGES_BLOCKED = {
  ...everyTable("zero rows"),
  demand_forecast_hourly: "refused",
};
// Nobody at all may delete from these four tables.
const DELETES_BLOCKED = {
  ...everyTable("zero rows"),
  employees: "refused",
  employee_pay: "refused",
  schedule_weeks: "refused",
  demand_forecast_hourly: "refused",
};

// ---------------------------------------------------------------------------
// Throwaway shifts
// ---------------------------------------------------------------------------

/** A stretch of the first day of the week the seed leaves empty. */
function inEmptyWeek(from: string, to: string) {
  const { emptyWeekStart } = demoWeeks(todayInTimeZone(NEW_YORK), 1);
  return {
    starts_at: zonedTimeToUtc(emptyWeekStart, from, NEW_YORK).toISOString(),
    ends_at: zonedTimeToUtc(emptyWeekStart, to, NEW_YORK).toISOString(),
  };
}

const HOUR_MS = 60 * 60 * 1000;
const hoursLater = (instant: string, hours: number) =>
  new Date(Date.parse(instant) + hours * HOUR_MS).toISOString();

type ThrowawayShift = {
  store_id?: string;
  employee_id: string | null;
  starts_at: string;
  ends_at: string;
  break_minutes?: number;
  status?: "draft" | "published";
};

async function insertShift(id: string, shift: ThrowawayShift) {
  return maya.db
    .from("shifts")
    .insert({ id, store_id: northside.storeId, ...shift })
    .select();
}

/**
 * Lets a test add shifts to Maya's store as Maya. Afterwards it deletes every
 * one of them, also those that should have been refused, and checks that her
 * shifts are exactly what they were.
 */
async function withThrowawayShifts(
  run: (
    add: (shift: ThrowawayShift) => ReturnType<typeof insertShift>,
  ) => Promise<void>,
) {
  const before = (await scheduleSeenBy(maya)).shifts;
  const ids: string[] = [];
  try {
    await run((shift) => {
      const id = randomUUID();
      ids.push(id);
      return insertShift(id, shift);
    });
  } finally {
    await maya.db.from("shifts").delete().in("id", ids);
  }
  expect((await scheduleSeenBy(maya)).shifts).toEqual(before);
}

const readShift = async (id: string) =>
  (await maya.db.from("shifts").select().eq("id", id).single()).data;

/** One of Sam's seeded shifts, from 4 to 8 PM. */
async function samsSeededShift() {
  const { data, error } = await maya.db
    .from("shifts")
    .select()
    .eq("employee_id", demoEmployees.sam.id)
    .order("starts_at")
    .limit(1)
    .single();
  if (error) throw error;
  return data;
}

// ---------------------------------------------------------------------------

describe("each person sees only their own store's schedule", () => {
  test("Maya sees all of Northside's schedule and nothing of Lakeshore's", async () => {
    const seen = await scheduleSeenBy(maya);
    expect(countsOf(seen)).toEqual({
      employees: 6,
      employee_pay: 6,
      employee_availability: 39,
      time_off: 1,
      shifts: 48,
      schedule_weeks: 2,
      demand_forecast_hourly: 737,
    });
    expect(storesIn(seen)).toEqual([northside.storeId]);
    expect(idsOf(seen.employees)).toEqual(idsOf(demoEmployeesOf("northside")));
  });

  test("Noor sees all of Lakeshore's schedule and nothing of Northside's", async () => {
    const seen = await scheduleSeenBy(noor);
    expect(countsOf(seen)).toEqual(LAKESHORE_COUNTS);
    expect(storesIn(seen)).toEqual([lakeshore.storeId]);
    expect(idsOf(seen.employees)).toEqual(idsOf(demoEmployeesOf("lakeshore")));
  });

  test("Theo (staff) sees the same rows as Noor, but no pay", async () => {
    const seen = await scheduleSeenBy(theo);
    expect(countsOf(seen)).toEqual({ ...LAKESHORE_COUNTS, employee_pay: 0 });
    expect(seen).toEqual({ ...(await scheduleSeenBy(noor)), employee_pay: [] });
  });

  test.each(scheduleTables)(
    "Noor cannot read Northside's %s even when asking by id or by store",
    async (table) => {
      const { id } = (await scheduleSeenBy(maya))[table][0];
      const answers = await Promise.all([
        noor.db.from(table).select().eq("id", id),
        noor.db.from(table).select().eq("store_id", northside.storeId),
      ]);
      for (const { data, error } of answers) {
        expect(error).toBeNull();
        expect(data).toEqual([]);
      }
    },
  );
});

describe("Noor cannot change Northside's schedule", () => {
  test("she cannot add a row to any table", async () => {
    const before = await scheduleSeenBy(maya);
    expect(await outcomesOf(attemptsToAdd(noor, before))).toEqual(
      everyTable("refused"),
    );
    expect(await scheduleSeenBy(maya)).toEqual(before);
  });

  test("she cannot change a row in any table", async () => {
    const before = await scheduleSeenBy(maya);
    expect(await outcomesOf(attemptsToChange(noor, northside.storeId))).toEqual(
      CHANGES_BLOCKED,
    );
    expect(await scheduleSeenBy(maya)).toEqual(before);
  });

  test("she cannot delete a row from any table", async () => {
    const before = await scheduleSeenBy(maya);
    expect(await outcomesOf(attemptsToDelete(noor, northside.storeId))).toEqual(
      DELETES_BLOCKED,
    );
    expect(await scheduleSeenBy(maya)).toEqual(before);
  });

  test("she cannot move her own rows into Northside", async () => {
    const mayaBefore = await scheduleSeenBy(maya);
    const own = await scheduleSeenBy(noor);
    const { db } = noor;
    const store_id = northside.storeId;
    // Each of these rows is tied to Lakeshore by another row, or would double
    // one that Northside has. So if the access rule ever let a move through, it
    // would stop on that instead.
    const moves = {
      employees: db
        .from("employees")
        .update({ store_id })
        .eq("id", own.employees[0].id),
      employee_pay: db
        .from("employee_pay")
        .update({ store_id })
        .eq("id", own.employee_pay[0].id),
      employee_availability: db
        .from("employee_availability")
        .update({ store_id })
        .eq("id", own.employee_availability[0].id),
      time_off: db
        .from("time_off")
        .update({ store_id })
        .eq("id", own.time_off[0].id),
      shifts: db.from("shifts").update({ store_id }).eq("id", own.shifts[0].id),
      schedule_weeks: db
        .from("schedule_weeks")
        .update({ store_id })
        .eq("id", own.schedule_weeks[0].id),
      demand_forecast_hourly: db
        .from("demand_forecast_hourly")
        .update({ store_id })
        .eq("id", own.demand_forecast_hourly[0].id),
    };
    expect(await outcomesOf(moves)).toEqual(everyTable("refused"));
    expect(await scheduleSeenBy(maya)).toEqual(mayaBefore);
    expect(await scheduleSeenBy(noor)).toEqual(own);
  });
});

describe("Theo (staff) can read his store's schedule but not change it", () => {
  test("he cannot add a row to any table", async () => {
    const before = await scheduleSeenBy(noor);
    expect(await outcomesOf(attemptsToAdd(theo, before))).toEqual(
      everyTable("refused"),
    );
    expect(await scheduleSeenBy(noor)).toEqual(before);
  });

  test("he cannot change a row in any table", async () => {
    const before = await scheduleSeenBy(noor);
    expect(await outcomesOf(attemptsToChange(theo, lakeshore.storeId))).toEqual(
      CHANGES_BLOCKED,
    );
    expect(await scheduleSeenBy(noor)).toEqual(before);
  });

  test("he cannot delete a row from any table", async () => {
    const before = await scheduleSeenBy(noor);
    expect(await outcomesOf(attemptsToDelete(theo, lakeshore.storeId))).toEqual(
      DELETES_BLOCKED,
    );
    expect(await scheduleSeenBy(noor)).toEqual(before);
  });
});

describe("pay is hidden from staff", () => {
  const { theo: theoPark, jules } = demoEmployees;

  /** The three ways to ask for pay: all of it, one person's, and by name. */
  const askForPay = ({ db }: Person) =>
    Promise.all([
      db
        .from("employee_pay")
        .select("employee_id, hourly_rate_cents")
        .order("employee_id"),
      db
        .from("employee_pay")
        .select("employee_id, hourly_rate_cents")
        .eq("employee_id", theoPark.id),
      db
        .from("employees")
        .select("id, full_name, employee_pay(hourly_rate_cents)")
        .order("id"),
    ]);

  test("Noor (owner) sees what everyone earns", async () => {
    const [all, one, byName] = await askForPay(noor);
    const theosPay = { employee_id: theoPark.id, hourly_rate_cents: 1600 };
    expect(all.data).toEqual([
      theosPay,
      { employee_id: jules.id, hourly_rate_cents: 2000 },
    ]);
    expect(one.data).toEqual([theosPay]);
    expect(byName.data).toEqual([
      {
        id: theoPark.id,
        full_name: "Theo Park",
        employee_pay: [{ hourly_rate_cents: 1600 }],
      },
      {
        id: jules.id,
        full_name: "Jules Tran",
        employee_pay: [{ hourly_rate_cents: 2000 }],
      },
    ]);
  });

  test("Theo (staff) sees no pay, not even his own, by any of the same questions", async () => {
    const [all, one, byName] = await askForPay(theo);
    for (const { error } of [all, one, byName]) expect(error).toBeNull();
    expect(all.data).toEqual([]);
    expect(one.data).toEqual([]);
    expect(byName.data).toEqual([
      { id: theoPark.id, full_name: "Theo Park", employee_pay: [] },
      { id: jules.id, full_name: "Jules Tran", employee_pay: [] },
    ]);
  });

  test("Theo cannot add pay or give himself a raise", async () => {
    const before = (await scheduleSeenBy(noor)).employee_pay;
    // He already has a pay row, so this could never add a second one.
    const added = await theo.db.from("employee_pay").insert({
      store_id: lakeshore.storeId,
      employee_id: theoPark.id,
      hourly_rate_cents: 9900,
    });
    expect(added.error?.code).toBe(NOT_ALLOWED);

    const raised = await theo.db
      .from("employee_pay")
      .update({ hourly_rate_cents: 9900 })
      .eq("employee_id", theoPark.id)
      .select();
    expect(raised.error).toBeNull();
    expect(raised.data).toEqual([]);
    expect((await scheduleSeenBy(noor)).employee_pay).toEqual(before);
  });
});

describe("Maya (owner) can change her own store's schedule", () => {
  test("she can add, edit and delete a shift, and updated_at moves on the edit", async () => {
    await withThrowawayShifts(async (add) => {
      const times = inEmptyWeek("16:00", "20:00");
      const added = await add({ employee_id: demoEmployees.sam.id, ...times });
      expect(added.error).toBeNull();
      expect(added.data).toHaveLength(1);
      const shift = added.data![0];
      expect(shift).toMatchObject({
        store_id: northside.storeId,
        employee_id: demoEmployees.sam.id,
        status: "draft",
        source: "manual",
        published_at: null,
      });
      expect(Date.parse(shift.starts_at)).toBe(Date.parse(times.starts_at));
      expect(Date.parse(shift.ends_at)).toBe(Date.parse(times.ends_at));

      const edited = await maya.db
        .from("shifts")
        .update({ note: "Bring the ladder" })
        .eq("id", shift.id)
        .select();
      expect(edited.error).toBeNull();
      expect(edited.data).toHaveLength(1);
      const after = await readShift(shift.id);
      expect(after).toEqual({
        ...shift,
        note: "Bring the ladder",
        updated_at: after?.updated_at,
      });
      expect(Date.parse(after!.updated_at)).toBeGreaterThan(
        Date.parse(shift.updated_at),
      );

      const deleted = await maya.db
        .from("shifts")
        .delete()
        .eq("id", shift.id)
        .select("id");
      expect(deleted.error).toBeNull();
      expect(deleted.data).toEqual([{ id: shift.id }]);
      expect(await readShift(shift.id)).toBeNull();
    });
  });

  test("she can add two open shifts at the same time", async () => {
    await withThrowawayShifts(async (add) => {
      const open = { employee_id: null, ...inEmptyWeek("12:00", "16:00") };
      for (const { data, error } of [await add(open), await add(open)]) {
        expect(error).toBeNull();
        expect(data).toHaveLength(1);
        expect(data![0].employee_id).toBeNull();
      }
    });
  });

  test("she can switch an employee off and on again", async () => {
    const before = await scheduleSeenBy(maya);
    const setActive = (is_active: boolean) =>
      maya.db
        .from("employees")
        .update({ is_active })
        .eq("id", demoEmployees.sam.id)
        .select("is_active");
    try {
      const { data, error } = await setActive(false);
      expect(error).toBeNull();
      expect(data).toEqual([{ is_active: false }]);
    } finally {
      await setActive(true);
    }
    const after = await scheduleSeenBy(maya);
    expect(after).toEqual({
      ...before,
      employees: withUpdatedAtOf(before.employees, after.employees),
    });
  });

  test("she can change an employee's pay and change it back", async () => {
    const before = await scheduleSeenBy(maya);
    const setPay = (hourly_rate_cents: number) =>
      maya.db
        .from("employee_pay")
        .update({ hourly_rate_cents })
        .eq("employee_id", demoEmployees.sam.id)
        .select("hourly_rate_cents");
    try {
      const { data, error } = await setPay(1850);
      expect(error).toBeNull();
      expect(data).toEqual([{ hourly_rate_cents: 1850 }]);
    } finally {
      await setPay(1800);
    }
    const after = await scheduleSeenBy(maya);
    expect(after).toEqual({
      ...before,
      employee_pay: withUpdatedAtOf(before.employee_pay, after.employee_pay),
    });
  });

  /** An edit moves updated_at for good, also when the edit is undone. */
  function withUpdatedAtOf<Row extends { updated_at: string }>(
    rows: Row[],
    newer: Row[],
  ) {
    return rows.map((row, index) => ({
      ...row,
      updated_at: newer[index]?.updated_at,
    }));
  }
});

describe("what even the owner cannot do", () => {
  test("Maya cannot add, change or delete the forecast", async () => {
    const before = await scheduleSeenBy(maya);
    const outcomes = await outcomesOf({
      add: attemptsToAdd(maya, before).demand_forecast_hourly,
      change: attemptsToChange(maya, northside.storeId).demand_forecast_hourly,
      delete: attemptsToDelete(maya, northside.storeId).demand_forecast_hourly,
    });
    expect(outcomes).toEqual({
      add: "refused",
      change: "refused",
      delete: "refused",
    });
    expect(await scheduleSeenBy(maya)).toEqual(before);
  });

  test("Maya cannot delete employees, their pay or a posted week", async () => {
    const before = await scheduleSeenBy(maya);
    const { employees, employee_pay, schedule_weeks } = attemptsToDelete(
      maya,
      northside.storeId,
    );
    expect(
      await outcomesOf({ employees, employee_pay, schedule_weeks }),
    ).toEqual({
      employees: "refused",
      employee_pay: "refused",
      schedule_weeks: "refused",
    });
    expect(await scheduleSeenBy(maya)).toEqual(before);
  });
});

describe("the database itself refuses a bad shift", () => {
  test("a shift that overlaps another shift of the same employee cannot be saved, even written straight to the database", async () => {
    await withThrowawayShifts(async (add) => {
      const seeded = await samsSeededShift();
      const overlapping = {
        starts_at: hoursLater(seeded.starts_at, 1),
        ends_at: hoursLater(seeded.ends_at, 1),
      };

      // A new shift.
      const added = await add({
        employee_id: demoEmployees.sam.id,
        ...overlapping,
      });
      expect(added.error?.code).toBe(OVERLAPS);
      expect(added.data).toBeNull();

      // A shift that was fine, moved on top of another one.
      const fine = await add({
        employee_id: demoEmployees.sam.id,
        ...inEmptyWeek("16:00", "20:00"),
      });
      expect(fine.error).toBeNull();
      const moved = await maya.db
        .from("shifts")
        .update(overlapping)
        .eq("id", fine.data![0].id)
        .select();
      expect(moved.error?.code).toBe(OVERLAPS);
      expect(await readShift(fine.data![0].id)).toEqual(fine.data![0]);
    });
  });

  test("a shift that starts exactly when the employee's other one ends is accepted", async () => {
    await withThrowawayShifts(async (add) => {
      const seeded = await samsSeededShift();
      const { data, error } = await add({
        employee_id: demoEmployees.sam.id,
        starts_at: seeded.ends_at,
        ends_at: hoursLater(seeded.ends_at, 1),
      });
      expect(error).toBeNull();
      expect(data).toHaveLength(1);
    });
  });

  test.each([
    {
      name: "a shift that ends before it starts",
      shift: () => {
        const { starts_at, ends_at } = inEmptyWeek("12:00", "16:00");
        return { starts_at: ends_at, ends_at: starts_at };
      },
      // Every bad range also breaks the rule about the break, and Postgres
      // names that one, because it checks the rules in alphabetical order.
      rule: "shifts_break_shorter_than_shift",
    },
    {
      name: "a shift longer than 16 hours",
      shift: () => inEmptyWeek("06:00", "22:15"),
      rule: "shifts_max_16_hours",
    },
    {
      name: "a break as long as the shift",
      shift: () => ({ ...inEmptyWeek("12:00", "16:00"), break_minutes: 240 }),
      rule: "shifts_break_shorter_than_shift",
    },
    {
      name: "a published shift without the time it was published",
      shift: () => ({
        ...inEmptyWeek("12:00", "16:00"),
        status: "published" as const,
      }),
      rule: "shifts_published_has_published_at",
    },
  ])("Maya cannot save $name", async ({ shift, rule }) => {
    await withThrowawayShifts(async (add) => {
      const { data, error } = await add({
        employee_id: demoEmployees.sam.id,
        ...shift(),
      });
      expect(error?.code).toBe(BREAKS_A_CHECK);
      expect(error?.message).toContain(`"${rule}"`);
      expect(data).toBeNull();
    });
  });

  test("a Northside shift cannot be given to a Lakeshore employee", async () => {
    await withThrowawayShifts(async (add) => {
      const { data, error } = await add({
        employee_id: demoEmployees.theo.id,
        ...inEmptyWeek("12:00", "16:00"),
      });
      expect(error?.code).toBe(NO_SUCH_LINKED_ROW);
      expect(data).toBeNull();
    });
  });
});

const INSTANTS = ["starts_at", "ends_at", "published_at", "hour_start"];

/**
 * Rows in a form that can be compared: without the columns that only the
 * database fills in, with every instant written the same way (the API writes
 * them differently from JavaScript), and sorted by the given columns.
 */
function comparable(rows: Record<string, unknown>[], ...sortBy: string[]) {
  const sortKey = (row: Record<string, unknown>) =>
    sortBy.map((column) => String(row[column])).join(" ");
  return rows
    .map((row) => {
      const rest = { ...row };
      delete rest.id;
      delete rest.created_at;
      delete rest.updated_at;
      for (const column of INSTANTS) {
        const value = rest[column];
        // Throws if it is not a real date and time.
        if (typeof value === "string") {
          rest[column] = new Date(Date.parse(value)).toISOString();
        }
      }
      return rest;
    })
    .toSorted((a, b) => (sortKey(a) < sortKey(b) ? -1 : 1));
}

// The unit tests check the rows that buildDemoSchedule makes. This checks that
// those same rows are what the database holds.
//
// The rows depend on the day the seed ran. If it ran before midnight on a
// Saturday, New York time, and this runs after, the two are a week apart and
// this fails. The same goes for a database seeded in an earlier week. Running
// `pnpm db:seed` again fixes both.
test("what Maya reads is exactly what the demo builders say", async () => {
  const store = await maya.db
    .from("stores")
    .select(
      "id, timezone, week_starts_on, store_hours(weekday, opens_at, closes_at, is_closed)",
    )
    .single();
  if (store.error) throw store.error;
  expect(store.data.timezone).toBe(NEW_YORK);
  const built = buildDemoSchedule("northside", todayInTimeZone(NEW_YORK), {
    storeId: store.data.id,
    timeZone: store.data.timezone,
    weekStartsOn: store.data.week_starts_on,
    openingHours: store.data.store_hours.map((row) => ({
      weekday: row.weekday,
      opensAt: row.opens_at,
      closesAt: row.closes_at,
      isClosed: row.is_closed,
    })),
  });

  const seen = await scheduleSeenBy(maya);
  // Employees are the only rows whose id comes from the builder.
  expect(idsOf(seen.employees)).toEqual(idsOf(built.employees));
  expect(comparable(seen.employees, "full_name")).toEqual(
    comparable(
      built.employees.map((row) => ({ ...row, user_id: null })),
      "full_name",
    ),
  );
  expect(comparable(seen.employee_pay, "employee_id")).toEqual(
    comparable(built.pay, "employee_id"),
  );
  const window = ["employee_id", "weekday", "available_from"];
  expect(comparable(seen.employee_availability, ...window)).toEqual(
    comparable(
      // The builder writes "24:00" and the database "24:00:00".
      built.availability.map((row) => ({
        ...row,
        available_from: `${row.available_from}:00`,
        available_to: `${row.available_to}:00`,
      })),
      ...window,
    ),
  );
  expect(comparable(seen.time_off, "starts_on")).toEqual(
    comparable(built.timeOff, "starts_on"),
  );
  expect(comparable(seen.shifts, "starts_at", "employee_id")).toEqual(
    comparable(
      // A seeded shift was typed in by a person, not suggested by Jambo.
      built.shifts.map((row) => ({ ...row, recommendation_id: null })),
      "starts_at",
      "employee_id",
    ),
  );
  expect(comparable(seen.schedule_weeks, "week_start_date")).toEqual(
    comparable(
      built.scheduleWeeks.map((row) => ({ ...row, published_by: maya.userId })),
      "week_start_date",
    ),
  );
  expect(comparable(seen.demand_forecast_hourly, "hour_start")).toEqual(
    comparable(built.forecast, "hour_start"),
  );
});

describe("a visitor who is not signed in", () => {
  test.each(scheduleTables)("cannot read %s", async (table) => {
    const { data, error } = await visitor().from(table).select();
    expect(error?.code).toBe(NOT_ALLOWED);
    expect(data).toBeNull();
  });
});
