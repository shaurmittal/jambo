import { describe, expect, test } from "vitest";
import { categoryOfKind } from "../domain/recommendation-enums";
import {
  markdownPayloadSchema,
  markdownPrices,
  parseRecommendationContent,
  reasonsSchema,
  reorderPayloadSchema,
  reorderTotals,
} from "../domain/recommendation-payloads";
import { addDays, weekdayOf } from "../time/calendar-day";
import { demoStores } from "./accounts";
import { buildDemoToday } from "./today";

// The expected dates, numbers and sentences in this file are written out by
// hand from "The demo store" in docs/04-phase-1.md, not worked out by the code
// under test.
const MONDAY = "2026-12-21";
const SATURDAY = "2026-12-26";
const SUNDAY = "2026-12-27";
// The clocks change on these two Sundays.
const CLOCKS_FORWARD = "2027-03-14";
const CLOCKS_BACK = "2027-11-07";
const SEED_DAYS = [MONDAY, SATURDAY, SUNDAY, CLOCKS_FORWARD, CLOCKS_BACK];

/** 3:30 PM in Columbus on Sunday, December 27. */
const AFTERNOON = new Date("2026-12-27T20:30:00.000Z");

const northside = {
  storeId: demoStores.northside.storeId,
  timeZone: "America/New_York",
};
const lakeshore = {
  storeId: demoStores.lakeshore.storeId,
  timeZone: "America/Chicago",
};

const buildNorthside = (seedDay = SUNDAY, now = AFTERNOON) =>
  buildDemoToday("northside", seedDay, now, northside);
const buildLakeshore = (seedDay = SUNDAY, now = AFTERNOON) =>
  buildDemoToday("lakeshore", seedDay, now, lakeshore);

const average = (numbers: number[]) =>
  numbers.reduce((a, b) => a + b, 0) / numbers.length;

describe("Northside's daily metrics", () => {
  const metricsOn = (seedDay: string, day: string) =>
    buildNorthside(seedDay).dailyMetrics.find(
      (row) => row.business_date === day,
    );

  // Yesterday, and the same weekday one week earlier.
  test.each([
    [MONDAY, "2026-12-20", "2026-12-13"],
    [SATURDAY, "2026-12-25", "2026-12-18"],
    [SUNDAY, "2026-12-26", "2026-12-19"],
    [CLOCKS_FORWARD, "2027-03-13", "2027-03-06"],
    [CLOCKS_BACK, "2027-11-06", "2027-10-30"],
  ])("seeding on %s: the numbers of the spec", (seedDay, yesterday, before) => {
    expect(metricsOn(seedDay, yesterday)).toMatchObject({
      sales_cents: 482_000,
      cogs_cents: 260_280,
      missed_demand_cents: 124_000,
      missed_demand_requests: 9,
      transactions: 51, // $4,820 / $95 = 50.7
    });
    expect(metricsOn(seedDay, before)).toMatchObject({
      sales_cents: 446_300,
      transactions: 47, // $4,463 / $95 = 46.98
    });
  });

  test("yesterday is up 8%, with a margin of 46.0%", () => {
    const yesterday = metricsOn(SUNDAY, "2026-12-26");
    const weekBefore = metricsOn(SUNDAY, "2026-12-19");
    if (!yesterday || !weekBefore) throw new Error("A day is missing");
    const change = yesterday.sales_cents / weekBefore.sales_cents - 1;
    expect(Math.round(change * 100)).toBe(8); // 4820 / 4463 = 1.07999
    const margin =
      (yesterday.sales_cents - yesterday.cogs_cents) / yesterday.sales_cents;
    expect((margin * 100).toFixed(1)).toBe("46.0");
  });

  test("are the 60 days up to yesterday", () => {
    const days = buildNorthside().dailyMetrics.map((row) => row.business_date);
    expect(days).toHaveLength(60);
    expect(days[0]).toBe("2026-10-28"); // 60 days before December 27
    expect(days[59]).toBe("2026-12-26");
  });

  test.each(SEED_DAYS)(
    "seeding on %s: every day once, and never the seed day",
    (seedDay) => {
      const days = buildNorthside(seedDay).dailyMetrics.map(
        (row) => row.business_date,
      );
      expect(new Set(days).size).toBe(60);
      expect(days.every((day) => day < seedDay)).toBe(true);
      expect(days).toContain(addDays(seedDay, -1));
      expect(days).toContain(addDays(seedDay, -60));
    },
  );

  test.each(SEED_DAYS)("seeding on %s: the numbers are plausible", (day) => {
    for (const row of buildNorthside(day).dailyMetrics) {
      const { business_date, sales_cents, cogs_cents, transactions } = row;
      for (const value of [
        sales_cents,
        cogs_cents,
        transactions,
        row.units,
        row.missed_demand_cents,
        row.missed_demand_requests,
      ]) {
        expect(Number.isInteger(value) && value >= 0, business_date).toBe(true);
      }
      const marginPct = ((sales_cents - cogs_cents) / sales_cents) * 100;
      expect(marginPct, business_date).toBeGreaterThanOrEqual(44);
      expect(marginPct, business_date).toBeLessThanOrEqual(50);
      // A $95 average sale, give or take the rounding to whole sales.
      expect(
        Math.abs(sales_cents / transactions - 9500),
        business_date,
      ).toBeLessThan(150);
      expect(row.units, business_date).toBeGreaterThanOrEqual(transactions);
      // Money was missed exactly when somebody asked.
      expect(row.missed_demand_cents > 0, business_date).toBe(
        row.missed_demand_requests > 0,
      );
      expect(row.labor_cost_cents, business_date).toBeNull();
    }
  });

  test.each(SEED_DAYS)("seeding on %s: weekends sell more", (seedDay) => {
    const rows = buildNorthside(seedDay).dailyMetrics;
    const isWeekend = (day: string) => [0, 6].includes(weekdayOf(day));
    const salesOf = (weekend: boolean) =>
      rows
        .filter((row) => isWeekend(row.business_date) === weekend)
        .map((row) => row.sales_cents);
    expect(average(salesOf(true))).toBeGreaterThan(average(salesOf(false)));
  });

  test("the days differ, and some have no missed demand", () => {
    const rows = buildNorthside().dailyMetrics;
    expect(new Set(rows.map((row) => row.sales_cents)).size).toBeGreaterThan(
      20,
    );
    const quietDays = rows.filter((row) => row.missed_demand_requests === 0);
    expect(quietDays.length).toBeGreaterThan(5);
    expect(quietDays.length).toBeLessThan(30);
  });
});

describe("Northside's cash outlook", () => {
  test("is $18,400 after the bills of the next 14 days", () => {
    const { cashOutlook } = buildNorthside();
    expect(cashOutlook).toHaveLength(1);
    expect(cashOutlook[0]).toMatchObject({
      as_of_date: "2026-12-27",
      horizon_days: 14,
      cash_after_bills_cents: 1_840_000,
    });
  });

  test("has a point for the seed day and each of the 14 days after it", () => {
    const points = buildNorthside().cashOutlook[0].daily_points;
    expect(points.map((point) => point.date)).toEqual([
      "2026-12-27",
      "2026-12-28",
      "2026-12-29",
      "2026-12-30",
      "2026-12-31",
      "2027-01-01",
      "2027-01-02",
      "2027-01-03",
      "2027-01-04",
      "2027-01-05",
      "2027-01-06",
      "2027-01-07",
      "2027-01-08",
      "2027-01-09",
      "2027-01-10",
    ]);
    expect(points[14].balanceCents).toBe(1_840_000);
    expect(points.every((point) => Number.isInteger(point.balanceCents))).toBe(
      true,
    );
  });

  test("sales come in most days, and a few bills go out", () => {
    const points = buildNorthside().cashOutlook[0].daily_points;
    const changes = points
      .slice(1)
      .map((point, index) => point.balanceCents - points[index].balanceCents);
    const billDays = changes.filter((change) => change < 0);
    expect(billDays.length).toBeGreaterThanOrEqual(2);
    expect(billDays.length).toBeLessThanOrEqual(4);
  });
});

test("Northside's weather is mostly sunny, 42 now, 52 high, 36 low", () => {
  expect(buildNorthside().weather).toEqual([
    {
      store_id: demoStores.northside.storeId,
      forecast_date: "2026-12-27",
      condition: "mostly_sunny",
      temp_now_f: 42,
      temp_high_f: 52,
      temp_low_f: 36,
      fetched_at: "2026-12-27T20:30:00.000Z",
    },
  ]);
});

describe("Northside's recommendations", () => {
  const [reorder, markdown] = buildNorthside().recommendations;

  test("are the reorder and the markdown, waiting for the owner", () => {
    const { recommendations } = buildNorthside();
    expect(recommendations.map((row) => row.kind)).toEqual([
      "reorder",
      "markdown",
    ]);
    for (const row of recommendations) {
      expect(row).toMatchObject({
        store_id: demoStores.northside.storeId,
        status: "pending",
        confidence: "early",
        for_date: "2026-12-27",
        expires_at: null,
        generated_by: "seed",
        generator_version: null,
      });
    }
  });

  test("the reorder", () => {
    expect(reorder).toMatchObject({
      category: "inventory",
      title: "Reorder Nike Air Max 90",
      impact_cents: 108_000,
      dedupe_key: "reorder:2026-12-27:nike-air-max-90",
      metrics: { chip: { text: "7 requests · High priority" } },
    });
    expect(reorder.payload).toEqual({
      style: "Nike Air Max 90",
      supplier: "Nike",
      unitCostCents: 9000,
      sizes: [
        { size: "8.5", quantity: 2 },
        { size: "9", quantity: 4 },
        { size: "9.5", quantity: 4 },
        { size: "10", quantity: 2 },
      ],
      arrivesOn: "2027-01-10",
    });
    expect(reorder.evidence).toEqual({
      sizes: [
        { size: "8.5", onHand: 0 },
        { size: "9", onHand: 0 },
        { size: "9.5", onHand: 0 },
        { size: "10", onHand: 0 },
      ],
      requests: {
        total: 7,
        days: 10,
        leftWithoutBuying: 4,
        boughtSomethingElse: 3,
        bySize: [
          { size: "8.5", count: 1 },
          { size: "9", count: 3 },
          { size: "9.5", count: 2 },
          { size: "10", count: 1 },
        ],
      },
    });
    expect(reorder.reasons_for).toEqual([
      "7 customers asked for sizes you're out of in the last 10 days, and 4 left without buying.",
      "It was selling about 5 pairs a week before it sold out 6 days ago.",
    ]);
    expect(reorder.reasons_against).toEqual([
      "Ties up $1,080 for about three weeks.",
      "Jambo is still calibrating, so the size split is based on only 5 weeks of sales.",
    ]);
  });

  test("the reorder is 12 pairs for $1,080", () => {
    expect(reorderTotals(reorderPayloadSchema.parse(reorder.payload))).toEqual({
      pairs: 12,
      costCents: 108_000,
    });
  });

  test("the markdown", () => {
    expect(markdown).toMatchObject({
      category: "pricing",
      title: "Mark down Fall Boots 25%",
      impact_cents: 93_000,
      dedupe_key: "markdown:2026-12-27:fall-boots",
      metrics: { chip: { text: "Stale stock · 41 days idle" } },
    });
    expect(markdown.payload).toEqual({
      style: "Fall Boots",
      percentOff: 25,
      originalPriceCents: 12_000,
      units: 31,
    });
    expect(markdown.evidence).toMatchObject({
      daysWithoutSale: 41,
      unitsOnShelf: 31,
      nextStockInWeeks: 5,
    });
    expect(markdown.reasons_for).toEqual([
      "31 pairs have not sold in 41 days.",
      "Spring stock arrives in about 5 weeks and needs the shelf space and the cash.",
    ]);
    expect(markdown.reasons_against).toEqual([
      "You give up $30 a pair, $930 in total, on pairs that might have sold at full price.",
      "Jambo has no markdown history for this store yet, so 25% is a starting point. 15% may be enough.",
    ]);
  });

  test("the markdown is $90, gives up $930 and brings back up to $2,790", () => {
    expect(
      markdownPrices(markdownPayloadSchema.parse(markdown.payload)),
    ).toEqual({
      newPriceCents: 9000,
      givenUpPerUnitCents: 3000,
      givenUpTotalCents: 93_000,
      backIfAllSellCents: 279_000,
    });
  });

  test("the markdown's weekly sales fade out and agree with 41 days idle", () => {
    const content = parseRecommendationContent(markdown);
    if (content?.kind !== "markdown") throw new Error("Not a markdown");
    const weeks = content.evidence.weeklyUnitsSold;
    // 41 days cover the last five whole weeks (35 days). The last sale, 42
    // days ago, falls in the week before those.
    expect(weeks.slice(-5)).toEqual([0, 0, 0, 0, 0]);
    expect(weeks.at(-6)).toBeGreaterThan(0);
    expect(weeks).toEqual([...weeks].sort((a, b) => b - a));
  });

  test.each([
    [MONDAY, "2027-01-04"],
    [SATURDAY, "2027-01-09"],
    [CLOCKS_FORWARD, "2027-03-28"],
    [CLOCKS_BACK, "2027-11-21"],
  ])("seeding on %s: the order arrives on %s", (seedDay, arrivesOn) => {
    expect(buildNorthside(seedDay).recommendations[0].payload).toMatchObject({
      arrivesOn,
    });
  });
});

describe("every seeded recommendation, in both stores", () => {
  const rows = SEED_DAYS.flatMap((seedDay) => [
    ...buildNorthside(seedDay).recommendations,
    ...buildLakeshore(seedDay).recommendations,
  ]);

  test.each(rows)("$dedupe_key fits the shape of its kind", (row) => {
    const { kind, payload, metrics, evidence } = row;
    // Equal, not only accepted: no key is misspelled or dropped.
    expect(parseRecommendationContent(row)).toEqual({
      kind,
      payload,
      metrics,
      evidence,
    });
    expect(row.category).toBe(categoryOfKind[kind]);
    expect(reasonsSchema.safeParse(row.reasons_for).success).toBe(true);
    expect(reasonsSchema.safeParse(row.reasons_against).success).toBe(true);
    expect(row.summary).toMatch(/^[^.]+\.$/); // One sentence.
  });
});

describe("Northside's activity", () => {
  const timesAt = (seedDay: string, now: string) =>
    buildNorthside(seedDay, new Date(now)).activity.map(
      (row) => row.occurred_at,
    );

  test("is the three events of the spec", () => {
    expect(
      buildNorthside().activity.map(({ actor_name, verb, summary }) => ({
        actor_name,
        verb,
        summary,
      })),
    ).toEqual([
      {
        actor_name: "Priya",
        verb: "logged a request for a size 9 Air Max.",
        summary: "The customer took the Samba instead.",
      },
      {
        actor_name: "Diego",
        verb: "received 12 pairs of Hoka Clifton 9 by voice.",
        summary: null,
      },
      {
        actor_name: "4 customers",
        verb: "were texted that their size is back in.",
        summary: null,
      },
    ]);
  });

  test("in the afternoon: 20 minutes ago, 1 hour ago, 9 AM", () => {
    // 3:30 PM in Columbus. 9 AM there is 14:00 UTC in winter.
    expect(timesAt(SUNDAY, "2026-12-27T20:30:00.000Z")).toEqual([
      "2026-12-27T20:10:00.000Z",
      "2026-12-27T19:30:00.000Z",
      "2026-12-27T14:00:00.000Z",
    ]);
  });

  test("at 1 AM, when 9 AM has not come yet: 3 hours ago", () => {
    // 1 AM in Columbus on December 27 is 06:00 UTC.
    expect(timesAt(SUNDAY, "2026-12-27T06:00:00.000Z")).toEqual([
      "2026-12-27T05:40:00.000Z",
      "2026-12-27T05:00:00.000Z",
      "2026-12-27T03:00:00.000Z",
    ]);
  });

  test("9 AM counts from 11 AM on", () => {
    // 11:00 AM: exactly 2 hours after 9 AM.
    expect(timesAt(SUNDAY, "2026-12-27T16:00:00.000Z")[2]).toBe(
      "2026-12-27T14:00:00.000Z",
    );
    // 10:59 AM: 3 hours earlier is 7:59 AM.
    expect(timesAt(SUNDAY, "2026-12-27T15:59:00.000Z")[2]).toBe(
      "2026-12-27T12:59:00.000Z",
    );
  });

  test("9 AM on the days the clocks change", () => {
    // In summer time from 2 AM on, so 9 AM is 13:00 UTC.
    expect(timesAt(CLOCKS_FORWARD, "2027-03-14T19:30:00.000Z")[2]).toBe(
      "2027-03-14T13:00:00.000Z",
    );
    // Back in winter time from 2 AM on, so 9 AM is 14:00 UTC.
    expect(timesAt(CLOCKS_BACK, "2027-11-07T20:30:00.000Z")[2]).toBe(
      "2027-11-07T14:00:00.000Z",
    );
  });
});

test("Northside's agenda: 5 weeks until spring stock", () => {
  const { agenda } = buildNorthside();
  expect(agenda).toHaveLength(1);
  expect(agenda[0]).toMatchObject({
    title: "5 weeks",
    detail: "until spring stock arrives and needs the shelf.",
    due_on: "2027-01-31", // 35 days after December 27
  });
});

describe("Lakeshore", () => {
  test("has its own rows in all six tables", () => {
    const built = buildLakeshore();
    expect(built.dailyMetrics).toHaveLength(14);
    expect(built.dailyMetrics[0].business_date).toBe("2026-12-13");
    expect(built.dailyMetrics[13].business_date).toBe("2026-12-26");
    expect(built.cashOutlook).toHaveLength(1);
    expect(built.weather).toHaveLength(1);
    expect(built.recommendations).toHaveLength(1);
    expect(built.activity).toHaveLength(1);
    expect(built.agenda).toHaveLength(1);
  });

  test("shares no headline with Northside", () => {
    const [ours, theirs] = [buildLakeshore(), buildNorthside()];
    expect(ours.cashOutlook[0].cash_after_bills_cents).not.toBe(
      theirs.cashOutlook[0].cash_after_bills_cents,
    );
    expect(ours.weather[0].temp_now_f).not.toBe(theirs.weather[0].temp_now_f);
    expect(theirs.recommendations.map((row) => row.title)).not.toContain(
      ours.recommendations[0].title,
    );
  });

  test("the cash line ends at its headline", () => {
    const [outlook] = buildLakeshore().cashOutlook;
    expect(outlook.daily_points).toHaveLength(outlook.horizon_days + 1);
    expect(outlook.daily_points.at(-1)?.balanceCents).toBe(
      outlook.cash_after_bills_cents,
    );
  });
});

describe("all rows", () => {
  test.each(SEED_DAYS)("seeding on %s: carry their own store", (seedDay) => {
    const storesOf = (built: ReturnType<typeof buildDemoToday>) => [
      ...new Set(
        Object.values(built).flatMap((rows) => rows.map((row) => row.store_id)),
      ),
    ];
    expect(storesOf(buildNorthside(seedDay))).toEqual([
      demoStores.northside.storeId,
    ]);
    expect(storesOf(buildLakeshore(seedDay))).toEqual([
      demoStores.lakeshore.storeId,
    ]);
  });

  test("the same input gives the same rows", () => {
    expect(buildNorthside()).toEqual(buildNorthside());
    expect(buildLakeshore()).toEqual(buildLakeshore());
  });

  test("a later run on the same day changes only the two moment columns", () => {
    const withoutMoments = (now: Date) => {
      const built = buildNorthside(SUNDAY, now);
      return {
        ...built,
        weather: built.weather.map((row) => ({ ...row, fetched_at: null })),
        activity: built.activity.map((row) => ({ ...row, occurred_at: null })),
      };
    };
    expect(withoutMoments(new Date("2026-12-27T23:45:00.000Z"))).toEqual(
      withoutMoments(AFTERNOON),
    );
  });
});
