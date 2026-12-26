import { afterAll, beforeAll, describe, expect, test } from "vitest";
import { demoStores } from "@/lib/demo/accounts";
import {
  howBlocked,
  NOT_ALLOWED,
  type Person,
  readOnlyTables,
  type SeenToday,
  signIn,
  todaySeenBy,
  visitor,
} from "./clients";

// Proves who can read the numbers on the Today page, and that nobody can write
// them through the API: only the seed can. The recommendations have a file of
// their own, recommendations-rls.test.ts.
//
// Nothing here changes a row, so the counts are exactly what the seed wrote.

const northside = demoStores.northside.storeId;
const lakeshore = demoStores.lakeshore.storeId;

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
});

const countsOf = (seen: SeenToday) =>
  Object.fromEntries(
    readOnlyTables.map((table) => [table, seen[table].length]),
  );

const storesIn = (seen: SeenToday) => [
  ...new Set(
    readOnlyTables.flatMap((table) => seen[table].map((row) => row.store_id)),
  ),
];

describe("each owner sees only their own store's numbers", () => {
  test("Maya sees all of Northside's rows and nothing of Lakeshore's", async () => {
    const seen = await todaySeenBy(maya);
    expect(countsOf(seen)).toEqual({
      daily_store_metrics: 60,
      cash_outlook: 1,
      weather_daily: 1,
      activity_events: 3,
      agenda_items: 1,
    });
    expect(storesIn(seen)).toEqual([northside]);
  });

  test("Noor sees all of Lakeshore's rows and nothing of Northside's", async () => {
    const seen = await todaySeenBy(noor);
    expect(countsOf(seen)).toEqual({
      daily_store_metrics: 14,
      cash_outlook: 1,
      weather_daily: 1,
      activity_events: 1,
      agenda_items: 1,
    });
    expect(storesIn(seen)).toEqual([lakeshore]);
  });

  test.each(readOnlyTables)(
    "neither owner can read the other's %s, even when asking by id or by store",
    async (table) => {
      for (const { owner, storeId, stranger } of [
        { owner: maya, storeId: northside, stranger: noor },
        { owner: noor, storeId: lakeshore, stranger: maya },
      ]) {
        const { id } = (await todaySeenBy(owner))[table][0];
        for (const { data, error } of await Promise.all([
          stranger.db.from(table).select().eq("id", id),
          stranger.db.from(table).select().eq("store_id", storeId),
        ])) {
          expect(error).toBeNull();
          expect(data).toEqual([]);
        }
      }
    },
  );
});

describe("Theo (staff)", () => {
  test.each(readOnlyTables.filter((table) => table !== "weather_daily"))(
    "reads nothing from %s, while Noor can read his store's rows there",
    async (table) => {
      expect((await todaySeenBy(noor))[table].length).toBeGreaterThan(0);
      const { data, error } = await theo.db.from(table).select();
      expect(error).toBeNull();
      expect(data).toEqual([]);
    },
  );

  test("reads his own store's weather and not Northside's", async () => {
    const { weather_daily } = await todaySeenBy(theo);
    expect(weather_daily).toHaveLength(1);
    expect(weather_daily[0].store_id).toBe(lakeshore);
    expect(weather_daily).toEqual((await todaySeenBy(noor)).weather_daily);

    const other = await theo.db
      .from("weather_daily")
      .select()
      .eq("store_id", northside);
    expect(other.error).toBeNull();
    expect(other.data).toEqual([]);
  });
});

test.each(readOnlyTables)(
  "a visitor who is not signed in cannot read %s",
  async (table) => {
    const { data, error } = await visitor().from(table).select();
    expect(error?.code).toBe(NOT_ALLOWED);
    expect(data).toBeNull();
  },
);

// ---------------------------------------------------------------------------
// Writing
// ---------------------------------------------------------------------------

/**
 * Tries to add, change and delete a real row of one table. The added copy has
 * an id that is taken, so if a rule ever let it through, it would stop on
 * "duplicate" and add nothing.
 */
function writeAttempts(
  { db }: Person,
  seen: SeenToday,
): Record<(typeof readOnlyTables)[number], Parameters<typeof howBlocked>[0][]> {
  const metrics = seen.daily_store_metrics[0];
  const cash = seen.cash_outlook[0];
  const weather = seen.weather_daily[0];
  const event = seen.activity_events[0];
  const item = seen.agenda_items[0];
  return {
    daily_store_metrics: [
      db.from("daily_store_metrics").insert(metrics),
      db
        .from("daily_store_metrics")
        .update({ sales_cents: 1 })
        .eq("id", metrics.id)
        .select("id"),
      db.from("daily_store_metrics").delete().eq("id", metrics.id).select("id"),
    ],
    cash_outlook: [
      db.from("cash_outlook").insert(cash),
      db
        .from("cash_outlook")
        .update({ cash_after_bills_cents: 1 })
        .eq("id", cash.id)
        .select("id"),
      db.from("cash_outlook").delete().eq("id", cash.id).select("id"),
    ],
    weather_daily: [
      db.from("weather_daily").insert(weather),
      db
        .from("weather_daily")
        .update({ temp_now_f: 1 })
        .eq("id", weather.id)
        .select("id"),
      db.from("weather_daily").delete().eq("id", weather.id).select("id"),
    ],
    activity_events: [
      db.from("activity_events").insert(event),
      db
        .from("activity_events")
        .update({ verb: "changed this." })
        .eq("id", event.id)
        .select("id"),
      db.from("activity_events").delete().eq("id", event.id).select("id"),
    ],
    agenda_items: [
      db.from("agenda_items").insert(item),
      db
        .from("agenda_items")
        .update({ title: "Changed" })
        .eq("id", item.id)
        .select("id"),
      db.from("agenda_items").delete().eq("id", item.id).select("id"),
    ],
  };
}

describe("nobody can write these tables through the API", () => {
  test.each(readOnlyTables)(
    "the owner, the other store's owner and staff cannot add, change or delete %s",
    async (table) => {
      for (const { owner, people } of [
        { owner: maya, people: [maya, noor] },
        { owner: noor, people: [noor, maya, theo] },
      ]) {
        const before = await todaySeenBy(owner);
        for (const person of people) {
          for (const attempt of writeAttempts(person, before)[table]) {
            expect(await howBlocked(attempt)).toBe("no privilege");
          }
        }
        expect((await todaySeenBy(owner))[table]).toEqual(before[table]);
      }
    },
  );
});
