import { execFileSync } from "node:child_process";
import { afterAll, beforeAll, describe, expect, test } from "vitest";
import { demoAccounts, demoStores } from "@/lib/demo/accounts";
import { demoEmployees, demoWeeks } from "@/lib/demo/schedule";
import { todayInTimeZone } from "@/lib/time/calendar-day";
import { zonedTimeToUtc } from "@/lib/time/zoned";
import {
  addSuggestion,
  historyOf,
  type Person,
  scheduleSeenBy,
  signIn,
  staffingSuggestion,
  todaySeenBy,
} from "./clients";

// Proves that `pnpm db:seed` can run again at any time: it gives the same demo
// data with the same ids, clears what was clicked together since, and does not
// sign anybody out.
//
// The data depends on the day, so these tests fail if midnight (store time)
// passes while they run. Running them again fixes that.

const SEED_TIMEOUT_MS = 60_000;

let maya: Person; // Owner of Northside Shoes.
let noor: Person; // Owner of Lakeshore Outfitters.
let theo: Person; // Staff at Lakeshore Outfitters.

// Every test uses these sessions after the seed has run. That only works
// because the seed does not reset a password that is already right.
//
// The seed runs once up front, because the tests compare with what they find:
// other test files leave decisions behind, which only the seed can clear.
beforeAll(async () => {
  runSeed();
  maya = await signIn("northsideOwner");
  noor = await signIn("lakeshoreOwner");
  theo = await signIn("lakeshoreStaff");
}, SEED_TIMEOUT_MS);

afterAll(async () => {
  for (const person of [maya, noor, theo]) {
    await person?.db.auth.signOut({ scope: "local" });
  }
});

/** Throws, with what the seed printed, when the seed fails. */
const runSeed = () => execFileSync("pnpm", ["db:seed"], { stdio: "pipe" });

/**
 * Columns that move with the clock: when a row was written, when the activity
 * happened ("20 minutes ago") and when the weather was fetched.
 */
const CLOCK_COLUMNS = ["created_at", "updated_at", "occurred_at", "fetched_at"];

function withoutClock(seen: Record<string, object[]>) {
  return Object.fromEntries(
    Object.entries(seen).map(([table, rows]) => [
      table,
      rows.map((row) =>
        Object.fromEntries(
          Object.entries(row).filter(
            ([column]) => !CLOCK_COLUMNS.includes(column),
          ),
        ),
      ),
    ]),
  );
}

/** Every row of both stores, in the schedule's tables and in Today's. */
const snapshot = async () => ({
  northside: withoutClock({
    ...(await scheduleSeenBy(maya)),
    ...(await todaySeenBy(maya)),
  }),
  lakeshore: withoutClock({
    ...(await scheduleSeenBy(noor)),
    ...(await todaySeenBy(noor)),
  }),
});

/** How many rows of the Today tables a store has right after the seed. */
const countsOf = (seen: Record<string, object[]>) => ({
  daily_store_metrics: seen.daily_store_metrics.length,
  cash_outlook: seen.cash_outlook.length,
  weather_daily: seen.weather_daily.length,
  recommendations: seen.recommendations.length,
  activity_events: seen.activity_events.length,
  agenda_items: seen.agenda_items.length,
});

describe("running the seed again", { timeout: SEED_TIMEOUT_MS }, () => {
  test("gives exactly the same rows, with the same ids", async () => {
    const before = await snapshot();
    expect(before.northside.shifts).toHaveLength(48);
    expect(before.lakeshore.shifts).toHaveLength(7);
    expect(countsOf(before.northside)).toEqual({
      daily_store_metrics: 60,
      cash_outlook: 1,
      weather_daily: 1,
      // The reorder, the markdown, and the shift the staffing rule suggests.
      recommendations: 3,
      activity_events: 3,
      agenda_items: 1,
    });
    expect(countsOf(before.lakeshore)).toEqual({
      daily_store_metrics: 14,
      cash_outlook: 1,
      weather_daily: 1,
      recommendations: 1,
      activity_events: 1,
      agenda_items: 1,
    });
    runSeed();
    expect(await snapshot()).toEqual(before);
  });

  test("removes a shift that was added since", async () => {
    const before = await snapshot();
    const timeZone = "America/New_York";
    const { emptyWeekStart } = demoWeeks(todayInTimeZone(timeZone), 1);
    const added = await maya.db
      .from("shifts")
      .insert({
        store_id: demoStores.northside.storeId,
        employee_id: demoEmployees.sam.id,
        starts_at: zonedTimeToUtc(
          emptyWeekStart,
          "16:00",
          timeZone,
        ).toISOString(),
        ends_at: zonedTimeToUtc(
          emptyWeekStart,
          "20:00",
          timeZone,
        ).toISOString(),
      })
      .select("id, status")
      .single();
    if (added.error) throw added.error;
    const { id, status } = added.data;
    try {
      expect(status).toBe("draft");
      expect((await scheduleSeenBy(maya)).shifts).toHaveLength(49);
      runSeed();
      const { data, error } = await maya.db
        .from("shifts")
        .select()
        .eq("id", id);
      expect(error).toBeNull();
      expect(data).toEqual([]);
      expect(await snapshot()).toEqual(before);
    } finally {
      // Only finds something when the seed failed to remove it.
      await maya.db.from("shifts").delete().eq("id", id);
    }
  });

  test("puts every recommendation back to pending, and clears the decisions and actions", async () => {
    const before = await snapshot();
    const seeded = async (person: Person, kind: "reorder" | "markdown") => {
      const { data, error } = await person.db
        .from("recommendations")
        .select("id")
        .eq("generated_by", "seed")
        .eq("kind", kind)
        .single();
      if (error) throw error;
      return data.id;
    };
    const skip = async (person: Person, id: string) => {
      const { error } = await person.db.rpc("skip_recommendation", {
        target_recommendation: id,
      });
      if (error) throw error;
    };
    const approve = async (
      person: Person,
      id: string,
      outcome: "done" | "needs_connection",
    ) => {
      const { error } = await person.db.rpc("approve_recommendation", {
        target_recommendation: id,
        outcome,
      });
      if (error) throw error;
    };

    await skip(maya, await seeded(maya, "markdown"));
    await approve(maya, await seeded(maya, "reorder"), "needs_connection");
    await skip(noor, await seeded(noor, "markdown"));
    // This one also put a shift on the schedule, which points back at it.
    const suggestion = await addSuggestion(
      maya,
      "northside",
      staffingSuggestion("northside", 400),
    );
    await approve(maya, suggestion.id, "done");
    expect((await historyOf(maya, suggestion.id)).shifts).toHaveLength(1);

    const decided = await snapshot();
    expect(decided.northside.recommendation_decisions).toHaveLength(3);
    expect(decided.northside.actions).toHaveLength(2);
    expect(decided.lakeshore.recommendation_decisions).toHaveLength(1);

    runSeed();

    const after = await snapshot();
    for (const store of [after.northside, after.lakeshore]) {
      expect(store.recommendations.length).toBeGreaterThan(0);
      for (const row of store.recommendations) {
        expect(row).toMatchObject({ status: "pending" });
      }
      expect(store.recommendation_decisions).toEqual([]);
      expect(store.actions).toEqual([]);
    }
    expect(after).toEqual(before);
  });

  // The rule's own test is in src/lib/domain/suggest-shifts.test.ts. This one
  // proves that the seed ran it on the real rows, and saved the answer.
  test("suggests Sam for the story Saturday, made by the staffing rule", async () => {
    runSeed();
    const timeZone = "America/New_York";
    const { storySaturday } = demoWeeks(todayInTimeZone(timeZone), 1);
    const { data, error } = await maya.db
      .from("recommendations")
      .select()
      .eq("kind", "add_shift");
    if (error) throw error;
    expect(data).toHaveLength(1);
    const startsAt = zonedTimeToUtc(storySaturday, "12:00", timeZone);
    expect(data[0]).toMatchObject({
      title: "Add Sam on Saturday, 12 to 4 PM",
      generated_by: "rules",
      generator_version: "rules-0",
      status: "pending",
      confidence: "early",
      impact_cents: 7200,
      dedupe_key: `add_shift:${storySaturday}:12:00-16:00`,
      payload: {
        employeeId: demoEmployees.sam.id,
        startsAt: startsAt.toISOString(),
        endsAt: zonedTimeToUtc(storySaturday, "16:00", timeZone).toISOString(),
        breakMinutes: 0,
      },
    });
    expect(Date.parse(data[0].expires_at ?? "")).toBe(startsAt.getTime());

    // Approving and undoing the very card the demo shows.
    const { id } = data[0];
    const approved = await maya.db.rpc("approve_recommendation", {
      target_recommendation: id,
      outcome: "done",
    });
    expect(approved.error).toBeNull();
    expect((await historyOf(maya, id)).shifts).toMatchObject([
      { employee_id: demoEmployees.sam.id, status: "draft", source: "jambo" },
    ]);
    const undone = await maya.db.rpc("undo_recommendation", {
      target_recommendation: id,
    });
    expect(undone.error).toBeNull();
    const after = await historyOf(maya, id);
    expect(after.shifts).toEqual([]);
    expect(after.recommendations[0].status).toBe("pending");
  });

  test("keeps the three demo users, with the same ids", async () => {
    runSeed();
    const people = {
      northsideOwner: maya,
      lakeshoreOwner: noor,
      lakeshoreStaff: theo,
    } satisfies Record<keyof typeof demoAccounts, Person>;
    for (const [account, person] of Object.entries(people)) {
      const again = await signIn(account as keyof typeof demoAccounts);
      await again.db.auth.signOut({ scope: "local" });
      expect(again.userId, account).toBe(person.userId);

      // The session from before the seed still works. This asks the server.
      const { data, error } = await person.db.auth.getUser();
      expect(error, account).toBeNull();
      expect(data.user?.id, account).toBe(person.userId);
    }
  });
});
