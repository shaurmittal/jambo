import { describe, expect, it } from "vitest";
import { demoStores } from "@/lib/demo/accounts";
import { buildDemoToday } from "@/lib/demo/today";
import { addDays, daysBetween } from "@/lib/time/calendar-day";
import {
  buildKpis,
  kpiHistoryRange,
  kpiRanges,
  parseCashPoints,
  parseKpiPeriod,
  type DailyMetrics,
  type DayRange,
  type KpiPeriod,
} from "./kpis";

const TODAY = "2027-01-02";

/** A day `daysAgo` before today, with plain numbers unless told otherwise. */
const dayAgo = (
  daysAgo: number,
  numbers: Partial<DailyMetrics> = {},
): DailyMetrics => ({
  day: addDays(TODAY, -daysAgo),
  salesCents: 100_00,
  cogsCents: 50_00,
  missedDemandCents: 0,
  missedDemandRequests: 0,
  ...numbers,
});

const build = (days: DailyMetrics[], period: KpiPeriod = "today") =>
  buildKpis({
    period,
    today: TODAY,
    days,
    cash: null,
    grossMarginTargetPct: 48,
  });

const daysAgo = (from: number, to: number, numbers?: Partial<DailyMetrics>) =>
  Array.from({ length: to - from + 1 }, (_, i) => dayAgo(from + i, numbers));

const length = ({ from, to }: DayRange) => daysBetween(from, to) + 1;

describe("the period", () => {
  it("reads the address bar, and falls back to today", () => {
    expect(parseKpiPeriod("week")).toBe("week");
    expect(parseKpiPeriod("month")).toBe("month");
    for (const odd of [undefined, "", "year", ["week", "month"]]) {
      expect(parseKpiPeriod(odd)).toBe("today");
    }
  });

  it("compares yesterday with the same weekday a week earlier", () => {
    expect(kpiRanges("today", TODAY)).toEqual({
      current: { from: "2027-01-01", to: "2027-01-01" },
      previous: { from: "2026-12-25", to: "2026-12-25" },
    });
  });

  it("compares 7 full days with the 7 before, and 30 with the 30 before", () => {
    expect(kpiRanges("week", TODAY)).toEqual({
      current: { from: "2026-12-26", to: "2027-01-01" },
      previous: { from: "2026-12-19", to: "2026-12-25" },
    });
    const month = kpiRanges("month", TODAY);
    expect(length(month.current)).toBe(30);
    expect(length(month.previous)).toBe(30);
    expect(addDays(month.previous.to, 1)).toBe(month.current.from);
  });

  it("asks for enough history for the comparison and the small charts", () => {
    expect(kpiHistoryRange("today", TODAY)).toEqual({
      from: "2026-12-19",
      to: "2027-01-01",
    });
    expect(length(kpiHistoryRange("month", TODAY))).toBe(60);
  });
});

describe("sales", () => {
  it("leaves out today, which is not finished", () => {
    expect(build([dayAgo(0, { salesCents: 999 })]).sales).toBeNull();
  });

  it("rounds the change to a whole percent, the same way up and down", () => {
    const change = (now: number, before: number) =>
      build([dayAgo(1, { salesCents: now }), dayAgo(8, { salesCents: before })])
        .sales?.changePct;
    expect(change(1075, 1000)).toBe(8);
    expect(change(925, 1000)).toBe(-8);
    expect(change(999, 1000)).toBe(0);
    expect(Object.is(change(999, 1000), 0)).toBe(true);
  });

  it("gives no change when there is nothing to compare with", () => {
    expect(build([dayAgo(1)]).sales).toEqual({
      salesCents: 100_00,
      changePct: null,
    });
    expect(
      build([dayAgo(1), dayAgo(8, { salesCents: 0 })]).sales?.changePct,
    ).toBeNull();
  });

  it("does not compare a full period with one that is half recorded", () => {
    expect(build(daysAgo(1, 10), "week").sales?.changePct).toBeNull();
    expect(build(daysAgo(1, 38), "month").sales?.changePct).toBeNull();
  });

  it("still compares months when the store closes one day a week", () => {
    // Closed on the weekday that falls 5 times in one period and 4 in the other.
    const open = daysAgo(1, 60).filter((_, index) => index % 7 !== 0);
    expect(build(open, "month").sales?.changePct).not.toBeNull();
  });

  it("sums the whole period", () => {
    const days = [
      ...daysAgo(1, 7, { salesCents: 200 }),
      ...daysAgo(8, 14, { salesCents: 100 }),
    ];
    expect(build(days, "week").sales).toEqual({
      salesCents: 1400,
      changePct: 100,
    });
  });
});

describe("gross margin", () => {
  const margin = (salesCents: number, cogsCents: number) =>
    build([dayAgo(1, { salesCents, cogsCents })]).grossMargin;

  it("is kept to one decimal and shown as a whole percent", () => {
    expect(margin(1000, 537)).toEqual({
      marginPct: 46.3,
      marginWholePct: 46,
      targetPct: 48,
      meetsTarget: false,
    });
  });

  it("meets the target when it is at the target as shown", () => {
    expect(margin(1000, 520)?.meetsTarget).toBe(true);
    expect(margin(1000, 524)).toMatchObject({
      marginPct: 47.6,
      marginWholePct: 48,
      meetsTarget: true,
    });
    expect(margin(1000, 526)?.meetsTarget).toBe(false);
  });

  it("can be below zero, and does not exist without sales", () => {
    expect(margin(1000, 1200)?.marginPct).toBe(-20);
    expect(margin(0, 0)).toBeNull();
  });
});

describe("missed demand", () => {
  it("is a real zero on a day nothing was missed, and null without data", () => {
    expect(build([dayAgo(1)]).missedDemand).toEqual({
      missedCents: 0,
      requests: 0,
      withoutPrice: 0,
    });
    expect(build([dayAgo(2)]).missedDemand).toBeNull();
  });
});

describe("the small charts", () => {
  it("hold 14 and 10 days, oldest first, ending yesterday", () => {
    const { salesSeries, missedDemandSeries } = build(daysAgo(0, 30));
    expect(salesSeries).toHaveLength(14);
    expect(salesSeries?.at(0)?.day).toBe("2026-12-19");
    expect(salesSeries?.at(-1)?.day).toBe("2027-01-01");
    expect(missedDemandSeries).toHaveLength(10);
  });

  it("keep a day without data as a gap, not a zero", () => {
    const { salesSeries } = build([dayAgo(1)]);
    expect(salesSeries?.at(-1)?.cents).toBe(100_00);
    expect(salesSeries?.at(-2)?.cents).toBeNull();
  });

  it("are null when no day has data", () => {
    expect(build([])).toMatchObject({
      sales: null,
      grossMargin: null,
      missedDemand: null,
      salesSeries: null,
      missedDemandSeries: null,
      highestMissedDay: null,
    });
  });

  it("mark the highest day of missed demand, the latest on a tie", () => {
    const days = [
      dayAgo(1, { missedDemandCents: 300 }),
      dayAgo(3, { missedDemandCents: 900 }),
      dayAgo(5, { missedDemandCents: 900 }),
    ];
    expect(build(days).highestMissedDay).toBe(addDays(TODAY, -3));
    expect(build([dayAgo(1)]).highestMissedDay).toBeNull();
  });
});

describe("the cash points", () => {
  it("are read from the JSON column", () => {
    expect(parseCashPoints([{ date: TODAY, balanceCents: -500 }])).toEqual([
      { day: TODAY, balanceCents: -500 },
    ]);
  });

  it("are empty when the column holds something else", () => {
    for (const odd of [null, {}, [{ date: "soon", balanceCents: 1 }], [1]]) {
      expect(parseCashPoints(odd)).toEqual([]);
    }
  });
});

it("gives the demo store the numbers in the spec", () => {
  const rows = buildDemoToday("northside", TODAY, new Date(`${TODAY}T15:00Z`), {
    storeId: demoStores.northside.storeId,
    timeZone: "America/New_York",
  });
  const [outlook] = rows.cashOutlook;
  const kpis = buildKpis({
    period: "today",
    today: TODAY,
    days: rows.dailyMetrics.map((row) => ({
      day: row.business_date,
      salesCents: row.sales_cents,
      cogsCents: row.cogs_cents,
      missedDemandCents: row.missed_demand_cents,
      missedDemandRequests: row.missed_demand_requests,
    })),
    cash: {
      asOfDay: outlook.as_of_date,
      horizonDays: outlook.horizon_days,
      cashAfterBillsCents: outlook.cash_after_bills_cents,
      points: parseCashPoints(outlook.daily_points),
    },
    grossMarginTargetPct: 48,
  });
  expect(kpis.sales).toEqual({ salesCents: 482_000, changePct: 8 });
  expect(kpis.grossMargin).toMatchObject({
    marginPct: 46,
    marginWholePct: 46,
    meetsTarget: false,
  });
  expect(kpis.missedDemand).toEqual({
    missedCents: 124_000,
    requests: 9,
    withoutPrice: 0,
  });
  expect(kpis.cash?.cashAfterBillsCents).toBe(1_840_000);
  expect(kpis.cash?.horizonDays).toBe(14);
  expect(kpis.cash?.points).toHaveLength(15);
});
