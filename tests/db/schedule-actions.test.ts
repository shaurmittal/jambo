import { execFileSync } from "node:child_process";
import { randomUUID } from "node:crypto";
import { afterAll, afterEach, beforeAll, describe, expect, test } from "vitest";
import { demoStores } from "@/lib/demo/accounts";
import { demoEmployees, demoWeeks } from "@/lib/demo/schedule";
import type { Database } from "@/lib/supabase/database.types";
import { addDays, todayInTimeZone } from "@/lib/time/calendar-day";
import { weekBounds, zonedTimeToUtc } from "@/lib/time/zoned";
import {
  NOT_ALLOWED,
  type Person,
  scheduleSeenBy,
  signIn,
  visitor,
} from "./clients";

// Proves the three things the schedule actions migration added: posting a week,
// the counter of deleted posted shifts, and saving an employee together with
// their pay and availability.
//
// These tests leave rows behind that nobody can delete through the API, on
// purpose: employees, their pay and posted weeks. The other test files compare
// the database with the seed exactly, so they would fail afterwards. That is
// why every test deletes its own shifts, and why the seed runs once more at the
// end of this file: it clears everything that was added to the two demo stores.
// If a run is stopped half-way, run `pnpm db:seed` by hand.
//
// Every test that posts a week takes its own week, months after the last one
// the seed fills, so the tests cannot disturb each other or the seeded weeks.

/** The other codes Postgres gives when a request breaks a rule. */
const BREAKS_A_CHECK = "23514";
const NOT_A_VALID_VALUE = "22023";

const SEED_TIMEOUT_MS = 60_000;
const HOUR_MS = 60 * 60 * 1000;

let maya: Person; // Owner of Northside Shoes, on New York time.
let noor: Person; // Owner of Lakeshore Outfitters, on Chicago time.
let theo: Person; // Staff at Lakeshore Outfitters.

let northside: TestStore;
let lakeshore: TestStore;

beforeAll(async () => {
  maya = await signIn("northsideOwner");
  noor = await signIn("lakeshoreOwner");
  theo = await signIn("lakeshoreStaff");
  northside = await readStore(maya, demoStores.northside.storeId);
  lakeshore = await readStore(noor, demoStores.lakeshore.storeId);
});

afterEach(deleteAddedShifts);

afterAll(async () => {
  try {
    // Throws, with what the seed printed, when the seed fails.
    execFileSync("pnpm", ["db:seed"], { stdio: "pipe" });
  } finally {
    // "local" ends only the sessions made here. The default would also sign
    // the demo users out of any browser they are using.
    for (const person of [maya, noor, theo]) {
      await person?.db.auth.signOut({ scope: "local" });
    }
  }
}, SEED_TIMEOUT_MS);

// ---------------------------------------------------------------------------
// Stores and weeks
// ---------------------------------------------------------------------------

type TestStore = {
  id: string;
  owner: Person;
  timeZone: string;
  /** Read once, so midnight passing during a run cannot move the weeks. */
  thisWeekStart: string;
};

async function readStore(owner: Person, id: string): Promise<TestStore> {
  const { data, error } = await owner.db
    .from("stores")
    .select("timezone, week_starts_on")
    .eq("id", id)
    .single();
  if (error) throw error;
  const { timezone: timeZone, week_starts_on } = data;
  const { thisWeekStart } = demoWeeks(
    todayInTimeZone(timeZone),
    week_starts_on,
  );
  return { id, owner, timeZone, thisWeekStart };
}

const weeksAfterThisOne = (store: TestStore, weeks: number) =>
  addDays(store.thisWeekStart, weeks * 7);

let weeksTaken = 0;

/**
 * The first day of a week no other test uses. The week after it is free too,
 * because some tests check that posting leaves the next week alone.
 */
function unusedWeek(store: TestStore): string {
  const week = weeksAfterThisOne(store, 20 + 2 * weeksTaken);
  weeksTaken += 1;
  return week;
}

/**
 * A week that is an hour shorter or longer than 7 x 24 hours, because the
 * clocks change in it. The search starts far beyond the weeks `unusedWeek`
 * gives out, and looks one year ahead, which always holds one of each.
 */
function weekLasting(hours: 167 | 169, store: TestStore): string {
  for (let weeks = 100; weeks < 154; weeks += 1) {
    const week = weeksAfterThisOne(store, weeks);
    const { start, end } = weekBounds(week, store.timeZone);
    if (end.getTime() - start.getTime() === hours * HOUR_MS) return week;
  }
  throw new Error(`No week of ${hours} hours in ${store.timeZone}`);
}

// ---------------------------------------------------------------------------
// Shifts
// ---------------------------------------------------------------------------

let addedShifts: { owner: Person; id: string }[] = [];

/**
 * Adds a one-hour draft shift as the store's owner, starting at this time on
 * the store's clock. Nobody is assigned to it, so it cannot overlap another.
 */
async function addDraft(store: TestStore, day: string, time: string) {
  const id = randomUUID();
  addedShifts.push({ owner: store.owner, id });
  const start = zonedTimeToUtc(day, time, store.timeZone);
  const { data, error } = await store.owner.db
    .from("shifts")
    .insert({
      id,
      store_id: store.id,
      employee_id: null,
      starts_at: start.toISOString(),
      ends_at: new Date(start.getTime() + HOUR_MS).toISOString(),
    })
    .select("status, published_at")
    .single();
  if (error) throw error;
  expect(data).toEqual({ status: "draft", published_at: null });
  return id;
}

async function deleteShift(store: TestStore, id: string) {
  const { data, error } = await store.owner.db
    .from("shifts")
    .delete()
    .eq("id", id)
    .select("id");
  expect(error).toBeNull();
  expect(data).toEqual([{ id }]);
}

async function deleteAddedShifts() {
  const leftOver = addedShifts;
  addedShifts = [];
  for (const { owner, id } of leftOver) {
    const { error } = await owner.db.from("shifts").delete().eq("id", id);
    if (error) throw error;
  }
}

/** Whether a shift is posted, and since when. */
async function postedStateOf(store: TestStore, id: string) {
  const { data, error } = await store.owner.db
    .from("shifts")
    .select("status, published_at")
    .eq("id", id)
    .single();
  if (error) throw error;
  return data;
}

const NEVER_POSTED = { status: "draft", published_at: null };

// ---------------------------------------------------------------------------
// Posting
// ---------------------------------------------------------------------------

const post = ({ db }: Pick<Person, "db">, storeId: string, week: string) =>
  db.rpc("post_schedule_week", { target_store: storeId, week_start: week });

/** Posts a week as the store's owner, which must work, and returns its row. */
async function postAsOwner(store: TestStore, week: string) {
  const { data, error } = await post(store.owner, store.id, week);
  if (error) throw error;
  return data;
}

/** Every `schedule_weeks` row of a week: none, or one once it was posted. */
async function weekRows(store: TestStore, week: string) {
  const { data, error } = await store.owner.db
    .from("schedule_weeks")
    .select()
    .eq("store_id", store.id)
    .eq("week_start_date", week);
  if (error) throw error;
  return data;
}

async function removedCount(store: TestStore, week: string) {
  const rows = await weekRows(store, week);
  expect(rows).toHaveLength(1);
  return rows[0].removed_since_published;
}

describe("posting a week", () => {
  test("posts every draft of the week, and records when and by whom", async () => {
    const week = unusedWeek(northside);
    const first = await addDraft(northside, week, "10:00");
    const second = await addDraft(northside, addDays(week, 3), "12:00");
    expect(await weekRows(northside, week)).toEqual([]);

    const posted = await postAsOwner(northside, week);

    expect(posted).toMatchObject({
      store_id: northside.id,
      week_start_date: week,
      published_by: maya.userId,
      removed_since_published: 0,
    });
    expect(await weekRows(northside, week)).toEqual([posted]);
    const postedNow = {
      status: "published",
      published_at: posted.published_at,
    };
    expect(await postedStateOf(northside, first)).toEqual(postedNow);
    expect(await postedStateOf(northside, second)).toEqual(postedNow);
  });

  // Late on Sunday in New York or Chicago is already Monday in UTC, so a week
  // cut at midnight UTC would fail here. Each store uses its own time zone.
  test.each(["northside", "lakeshore"] as const)(
    "the week of %s runs from midnight to midnight on the store's own clock",
    async (key) => {
      const store = { northside, lakeshore }[key];
      const week = unusedWeek(store);
      const dayBefore = await addDraft(store, addDays(week, -1), "23:30");
      const firstMoment = await addDraft(store, week, "00:00");
      const lastEvening = await addDraft(store, addDays(week, 6), "23:30");
      const nextWeek = await addDraft(store, addDays(week, 7), "00:00");

      const { published_at } = await postAsOwner(store, week);

      const postedNow = { status: "published", published_at };
      expect(await postedStateOf(store, firstMoment)).toEqual(postedNow);
      expect(await postedStateOf(store, lastEvening)).toEqual(postedNow);
      expect(await postedStateOf(store, dayBefore)).toEqual(NEVER_POSTED);
      expect(await postedStateOf(store, nextWeek)).toEqual(NEVER_POSTED);
      expect(await weekRows(store, addDays(week, 7))).toEqual([]);
    },
  );

  // Counting 7 x 24 hours from Monday would end the short week an hour late and
  // the long week an hour early. Each of the two shifts catches one of those.
  test.each([
    { hours: 167, change: "forward" },
    { hours: 169, change: "back" },
  ] as const)(
    "a week in which the clocks go $change lasts $hours hours",
    async ({ hours }) => {
      const week = weekLasting(hours, northside);
      const lastEvening = await addDraft(northside, addDays(week, 6), "23:30");
      const nextWeek = await addDraft(northside, addDays(week, 7), "00:00");

      const { published_at } = await postAsOwner(northside, week);

      expect(await postedStateOf(northside, lastEvening)).toEqual({
        status: "published",
        published_at,
      });
      expect(await postedStateOf(northside, nextWeek)).toEqual(NEVER_POSTED);
    },
  );

  test("posting again posts the new drafts and keeps one row for the week", async () => {
    const week = unusedWeek(northside);
    const early = await addDraft(northside, week, "10:00");
    const firstPost = await postAsOwner(northside, week);
    const late = await addDraft(northside, week, "14:00");

    const secondPost = await postAsOwner(northside, week);

    expect(secondPost.id).toBe(firstPost.id);
    expect(Date.parse(secondPost.published_at)).toBeGreaterThan(
      Date.parse(firstPost.published_at),
    );
    expect(await weekRows(northside, week)).toEqual([secondPost]);
    expect(await postedStateOf(northside, late)).toEqual({
      status: "published",
      published_at: secondPost.published_at,
    });
    // The first shift did not change, so it keeps the time it was posted.
    expect(await postedStateOf(northside, early)).toEqual({
      status: "published",
      published_at: firstPost.published_at,
    });
  });

  test("a day that is not the first of the store's week is refused, and nothing changes", async () => {
    const week = unusedWeek(northside);
    const draft = await addDraft(northside, addDays(week, 3), "10:00");
    // The day after the first, and the day before it.
    for (const wrongDay of [addDays(week, 1), addDays(week, -1)]) {
      const { data, error } = await post(maya, northside.id, wrongDay);
      expect(error?.code).toBe(NOT_A_VALID_VALUE);
      expect(data).toBeNull();
      expect(await weekRows(northside, wrongDay)).toEqual([]);
    }
    expect(await postedStateOf(northside, draft)).toEqual(NEVER_POSTED);
    expect(await weekRows(northside, week)).toEqual([]);
  });
});

describe("counting the posted shifts that were deleted since", () => {
  test("each deleted posted shift adds one, and posting again starts over", async () => {
    const week = unusedWeek(northside);
    const first = await addDraft(northside, week, "10:00");
    const second = await addDraft(northside, week, "12:00");
    await postAsOwner(northside, week);
    expect(await removedCount(northside, week)).toBe(0);

    await deleteShift(northside, first);
    expect(await removedCount(northside, week)).toBe(1);
    await deleteShift(northside, second);
    expect(await removedCount(northside, week)).toBe(2);

    const postedAgain = await postAsOwner(northside, week);
    expect(postedAgain.removed_since_published).toBe(0);
    expect(await removedCount(northside, week)).toBe(0);
  });

  test("a draft that was never posted does not count", async () => {
    const week = unusedWeek(northside);
    await postAsOwner(northside, week);
    const draft = await addDraft(northside, week, "10:00");
    await deleteShift(northside, draft);
    expect(await removedCount(northside, week)).toBe(0);
  });

  // The team has seen this shift, so its disappearance is a change they must
  // hear about, even though it was a draft again when it was deleted.
  test("a posted shift that was edited back to a draft does count", async () => {
    const week = unusedWeek(northside);
    const id = await addDraft(northside, week, "10:00");
    const { published_at } = await postAsOwner(northside, week);
    const edited = await maya.db
      .from("shifts")
      .update({ status: "draft", note: "Bring the ladder" })
      .eq("id", id)
      .select("status, published_at");
    expect(edited.error).toBeNull();
    expect(edited.data).toEqual([{ status: "draft", published_at }]);

    await deleteShift(northside, id);
    expect(await removedCount(northside, week)).toBe(1);
  });

  test("a shift late on the week's last evening counts for its own week", async () => {
    const week = unusedWeek(northside);
    const nextWeek = addDays(week, 7);
    const sundayNight = await addDraft(northside, addDays(week, 6), "23:30");
    const mondayMidnight = await addDraft(northside, nextWeek, "00:00");
    await postAsOwner(northside, week);
    await postAsOwner(northside, nextWeek);

    await deleteShift(northside, sundayNight);
    expect(await removedCount(northside, week)).toBe(1);
    expect(await removedCount(northside, nextWeek)).toBe(0);

    await deleteShift(northside, mondayMidnight);
    expect(await removedCount(northside, week)).toBe(1);
    expect(await removedCount(northside, nextWeek)).toBe(1);
  });
});

/**
 * Checks that somebody is refused in a store, and that its owner still sees
 * exactly the same rows afterwards, down to the time each was last edited.
 */
async function expectRefused(
  store: TestStore,
  attempt: () => PromiseLike<{
    data: unknown;
    error: { code: string } | null;
  }>,
) {
  const before = await scheduleSeenBy(store.owner);
  const { data, error } = await attempt();
  expect(error?.code).toBe(NOT_ALLOWED);
  expect(data).toBeNull();
  expect(await scheduleSeenBy(store.owner)).toEqual(before);
}

describe("who may post a week", () => {
  // Each of these tries a week with a draft waiting, so that a post that got
  // through would show. The posted week matters too: there the database would
  // have to change a row instead of adding one, which is a different rule.
  async function weeksWithADraft(store: TestStore) {
    const neverPosted = unusedWeek(store);
    const postedBefore = unusedWeek(store);
    await postAsOwner(store, postedBefore);
    await addDraft(store, neverPosted, "10:00");
    await addDraft(store, postedBefore, "10:00");
    return [neverPosted, postedBefore];
  }

  test("Theo (staff) cannot post a week of his own store", async () => {
    for (const week of await weeksWithADraft(lakeshore)) {
      await expectRefused(lakeshore, () => post(theo, lakeshore.id, week));
    }
  });

  test("Noor cannot post a week of Northside", async () => {
    for (const week of await weeksWithADraft(northside)) {
      await expectRefused(northside, () => post(noor, northside.id, week));
    }
  });

  test("Maya cannot post a week of Lakeshore", async () => {
    for (const week of await weeksWithADraft(lakeshore)) {
      await expectRefused(lakeshore, () => post(maya, lakeshore.id, week));
    }
  });

  test("a visitor who is not signed in cannot post a week", async () => {
    for (const week of await weeksWithADraft(northside)) {
      await expectRefused(northside, () =>
        post({ db: visitor() }, northside.id, week),
      );
    }
  });
});

// ---------------------------------------------------------------------------
// Saving an employee
// ---------------------------------------------------------------------------

type SaveArguments = Database["public"]["Functions"]["save_employee"]["Args"];
type Details = Omit<SaveArguments, "target_store" | "target_employee">;

const save = (
  { db }: Pick<Person, "db">,
  storeId: string,
  /** Null adds a new person. */
  employeeId: string | null,
  details: Details,
) =>
  db.rpc("save_employee", {
    target_store: storeId,
    ...details,
    // Leaving the employee out is what adds a new person.
    ...(employeeId === null ? {} : { target_employee: employeeId }),
  });

const rowan: Details = {
  new_full_name: "Rowan Ellis",
  new_role_title: "Sales associate",
  new_max_weekly_hours: 24,
  new_color: "mustard",
  new_hourly_rate_cents: 1750,
  new_availability: [
    { weekday: 1, from: "10:00", to: "14:00" },
    { weekday: 1, from: "18:00", to: "24:00" },
    { weekday: 6, from: "00:00", to: "24:00" },
  ],
};

/** Different from `rowan` in every detail. */
const rowanChanged: Details = {
  new_full_name: "Rowan Ellis-Park",
  new_role_title: "Floor lead",
  new_max_weekly_hours: 37.5,
  new_color: "success",
  new_hourly_rate_cents: 2200,
  new_availability: [{ weekday: 3, from: "09:00", to: "17:00" }],
};

/** Adds Rowan to Northside as Maya, which must work, and returns the id. */
async function addRowan() {
  const { data, error } = await save(maya, northside.id, null, rowan);
  if (error) throw error;
  return data;
}

/** An employee as Maya sees them, with all their pay rows and windows. */
async function readEmployee(id: string) {
  const [employee, pay, windows] = await Promise.all([
    maya.db
      .from("employees")
      .select(
        "store_id, full_name, role_title, max_weekly_hours, color, is_active, user_id",
      )
      .eq("id", id)
      .single(),
    maya.db
      .from("employee_pay")
      .select("store_id, hourly_rate_cents")
      .eq("employee_id", id),
    maya.db
      .from("employee_availability")
      .select("store_id, weekday, available_from, available_to")
      .eq("employee_id", id)
      .order("weekday")
      .order("available_from"),
  ]);
  for (const { error } of [employee, pay, windows]) if (error) throw error;
  return { employee: employee.data, pay: pay.data, windows: windows.data };
}

describe("saving an employee", () => {
  test("adds the person, one pay row and their availability, and returns the id", async () => {
    const before = await scheduleSeenBy(maya);
    const id = await addRowan();

    const store_id = northside.id;
    expect(await readEmployee(id)).toEqual({
      employee: {
        store_id,
        full_name: "Rowan Ellis",
        role_title: "Sales associate",
        max_weekly_hours: 24,
        color: "mustard",
        is_active: true,
        user_id: null,
      },
      pay: [{ store_id, hourly_rate_cents: 1750 }],
      windows: [
        {
          store_id,
          weekday: 1,
          available_from: "10:00:00",
          available_to: "14:00:00",
        },
        {
          store_id,
          weekday: 1,
          available_from: "18:00:00",
          available_to: "24:00:00",
        },
        {
          store_id,
          weekday: 6,
          available_from: "00:00:00",
          available_to: "24:00:00",
        },
      ],
    });

    // And nothing else in the store changed.
    const after = await scheduleSeenBy(maya);
    expect({
      ...after,
      employees: after.employees.filter((row) => row.id !== id),
      employee_pay: after.employee_pay.filter((row) => row.employee_id !== id),
      employee_availability: after.employee_availability.filter(
        (row) => row.employee_id !== id,
      ),
    }).toEqual(before);
  });

  test("changes every detail, and replaces the pay and the availability", async () => {
    const id = await addRowan();
    const { data, error } = await save(maya, northside.id, id, rowanChanged);
    expect(error).toBeNull();
    expect(data).toBe(id);

    const store_id = northside.id;
    expect(await readEmployee(id)).toEqual({
      employee: {
        store_id,
        full_name: "Rowan Ellis-Park",
        role_title: "Floor lead",
        max_weekly_hours: 37.5,
        color: "success",
        is_active: true,
        user_id: null,
      },
      pay: [{ store_id, hourly_rate_cents: 2200 }],
      windows: [
        {
          store_id,
          weekday: 3,
          available_from: "09:00:00",
          available_to: "17:00:00",
        },
      ],
    });
  });

  // Somebody can leave an edit form open while another manager deactivates the
  // person. Saving that form must not switch them back on.
  test("leaves a deactivated person deactivated", async () => {
    const id = await addRowan();
    const off = await maya.db
      .from("employees")
      .update({ is_active: false })
      .eq("id", id)
      .select("id");
    expect(off.error).toBeNull();
    expect(off.data).toHaveLength(1);

    const { error } = await save(maya, northside.id, id, rowanChanged);
    expect(error).toBeNull();
    const { employee } = await readEmployee(id);
    expect(employee).toMatchObject({
      full_name: "Rowan Ellis-Park",
      is_active: false,
    });
  });

  test("an empty list of windows leaves the person with none", async () => {
    const id = await addRowan();
    const { error } = await save(maya, northside.id, id, {
      ...rowan,
      new_availability: [],
    });
    expect(error).toBeNull();
    expect((await readEmployee(id)).windows).toEqual([]);
  });

  // The function writes the employee first, then the pay, then the windows. So
  // both of these fail after the employee was already written. The good window
  // in front of the bad one checks that it does not stay behind either.
  describe.each([
    {
      name: "a window that ends before it starts",
      bad: {
        new_availability: [
          { weekday: 2, from: "09:00", to: "17:00" },
          { weekday: 4, from: "17:00", to: "09:00" },
        ],
      },
    },
    { name: "a negative rate", bad: { new_hourly_rate_cents: -1 } },
  ])("is all or nothing: with $name", ({ bad }) => {
    test("no new person is left behind", async () => {
      const before = await scheduleSeenBy(maya);
      const { data, error } = await save(maya, northside.id, null, {
        ...rowan,
        ...bad,
      });
      expect(error?.code).toBe(BREAKS_A_CHECK);
      expect(data).toBeNull();
      expect(await scheduleSeenBy(maya)).toEqual(before);
    });

    test("an existing person stays exactly as they were", async () => {
      const id = await addRowan();
      const before = await scheduleSeenBy(maya);
      const { data, error } = await save(maya, northside.id, id, {
        ...rowanChanged,
        ...bad,
      });
      expect(error?.code).toBe(BREAKS_A_CHECK);
      expect(data).toBeNull();
      expect(await scheduleSeenBy(maya)).toEqual(before);
    });
  });
});

describe("who may save an employee", () => {
  test("Theo (staff) cannot add or change anyone in his own store, and still sees no pay", async () => {
    await expectRefused(lakeshore, () => save(theo, lakeshore.id, null, rowan));
    // Himself and a co-worker.
    for (const { id } of [demoEmployees.theo, demoEmployees.jules]) {
      await expectRefused(lakeshore, () =>
        save(theo, lakeshore.id, id, rowanChanged),
      );
    }
    const pay = await theo.db.from("employee_pay").select();
    expect(pay.error).toBeNull();
    expect(pay.data).toEqual([]);
  });

  test("Noor cannot add a person to Northside", async () => {
    await expectRefused(northside, () => save(noor, northside.id, null, rowan));
  });

  // Naming her own store passes the check on the store, so this proves that the
  // employee must belong to that store as well.
  test("Noor cannot change a Northside employee, whichever store she names", async () => {
    const { id } = demoEmployees.sam;
    const own = await scheduleSeenBy(noor);
    for (const store of [lakeshore, northside]) {
      await expectRefused(northside, () =>
        save(noor, store.id, id, rowanChanged),
      );
    }
    expect(await scheduleSeenBy(noor)).toEqual(own);
  });

  test("Maya cannot change a Lakeshore employee, whichever store she names", async () => {
    const { id } = demoEmployees.jules;
    const own = await scheduleSeenBy(maya);
    for (const store of [northside, lakeshore]) {
      await expectRefused(lakeshore, () =>
        save(maya, store.id, id, rowanChanged),
      );
    }
    expect(await scheduleSeenBy(maya)).toEqual(own);
  });

  test("a visitor who is not signed in cannot add or change anyone", async () => {
    for (const id of [null, demoEmployees.sam.id]) {
      await expectRefused(northside, () =>
        save({ db: visitor() }, northside.id, id, rowanChanged),
      );
    }
  });
});
