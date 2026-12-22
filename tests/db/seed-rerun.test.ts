import { execFileSync } from "node:child_process";
import { afterAll, beforeAll, describe, expect, test } from "vitest";
import { demoAccounts, demoStores } from "@/lib/demo/accounts";
import { demoEmployees, demoWeeks } from "@/lib/demo/schedule";
import { todayInTimeZone } from "@/lib/time/calendar-day";
import { zonedTimeToUtc } from "@/lib/time/zoned";
import {
  type Person,
  scheduleSeenBy,
  type SeenSchedule,
  signIn,
} from "./clients";

// Proves that `pnpm db:seed` can run again at any time: it gives the same demo
// data with the same ids, clears what was clicked together since, and does not
// sign anybody out.
//
// The data depends on the day, so these tests fail if midnight on a Saturday
// (store time) passes while they run, or if the database was last seeded in an
// earlier week. Running them again fixes both.

const SEED_TIMEOUT_MS = 60_000;

let maya: Person; // Owner of Northside Shoes.
let noor: Person; // Owner of Lakeshore Outfitters.
let theo: Person; // Staff at Lakeshore Outfitters.

// Every test uses these sessions after the seed has run. That only works
// because the seed does not reset a password that is already right.
beforeAll(async () => {
  maya = await signIn("northsideOwner");
  noor = await signIn("lakeshoreOwner");
  theo = await signIn("lakeshoreStaff");
});

afterAll(async () => {
  for (const person of [maya, noor, theo]) {
    await person?.db.auth.signOut({ scope: "local" });
  }
});

/** Throws, with what the seed printed, when the seed fails. */
const runSeed = () => execFileSync("pnpm", ["db:seed"], { stdio: "pipe" });

/** Every column except the two that say when a row was written. */
function withoutTimestamps(seen: SeenSchedule) {
  return Object.fromEntries(
    Object.entries(seen).map(([table, rows]) => [
      table,
      rows.map((row) => {
        const rest: Partial<typeof row> = { ...row };
        delete rest.created_at;
        delete rest.updated_at;
        return rest;
      }),
    ]),
  );
}

const snapshot = async () => ({
  northside: withoutTimestamps(await scheduleSeenBy(maya)),
  lakeshore: withoutTimestamps(await scheduleSeenBy(noor)),
});

describe("running the seed again", { timeout: SEED_TIMEOUT_MS }, () => {
  test("gives exactly the same rows, with the same ids", async () => {
    const before = await snapshot();
    expect(before.northside.shifts).toHaveLength(48);
    expect(before.lakeshore.shifts).toHaveLength(7);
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
