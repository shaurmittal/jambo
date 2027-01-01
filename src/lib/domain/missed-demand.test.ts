import { describe, expect, test } from "vitest";
import { addDays } from "@/lib/time/calendar-day";
import { buildKpis, kpiRanges } from "./kpis";
import {
  buildDemandView,
  countRequestsInto,
  demandByStyle,
  demandRange,
  demandTotals,
  findStyle,
  parseDemandPeriod,
  type DemandRequest,
} from "./missed-demand";

const TODAY = "2027-01-02";
let nextId = 0;

function request(more: Partial<DemandRequest> = {}): DemandRequest {
  const day = more.day ?? "2027-01-01";
  nextId += 1;
  return {
    id: `request-${nextId}`,
    day,
    requestedAt: `${day}T17:00:00+00:00`,
    styleId: "air-max",
    styleName: "Nike Air Max 90",
    size: "9",
    outcome: "left",
    boughtInstead: null,
    valueCents: 150_00,
    loggedBy: "Priya Shah",
    ...more,
  };
}

describe("demandTotals", () => {
  test("counts what became of people, and adds up the prices", () => {
    expect(
      demandTotals([
        request(),
        request({ outcome: "bought_other", valueCents: 100_00 }),
        request({ outcome: "will_wait", valueCents: 80_00 }),
      ]),
    ).toEqual({
      requests: 3,
      valueCents: 330_00,
      withoutValue: 0,
      left: 1,
      boughtOther: 1,
      willWait: 1,
      leftValueCents: 150_00,
      boughtOtherValueCents: 100_00,
    });
  });

  test("an unknown amount is counted as unknown, not as $0", () => {
    expect(
      demandTotals([
        request(),
        request({ valueCents: null, outcome: "bought_other" }),
      ]),
    ).toMatchObject({
      requests: 2,
      valueCents: 150_00,
      withoutValue: 1,
      boughtOtherValueCents: null,
    });
    expect(demandTotals([request({ valueCents: null })]).valueCents).toBeNull();
  });

  test("no requests are a real zero", () => {
    expect(demandTotals([])).toMatchObject({ requests: 0, valueCents: 0 });
  });
});

describe("demandByStyle", () => {
  test("ranks by requests, and puts the more valuable first on a tie", () => {
    const styles = demandByStyle([
      request({ styleId: "a", styleName: "Cheap", valueCents: 10_00 }),
      request({ styleId: "b", styleName: "Dear", valueCents: 500_00 }),
      request({ styleId: "c", styleName: "Wanted", valueCents: 20_00 }),
      request({ styleId: "c", styleName: "Wanted", valueCents: 20_00 }),
    ]);
    expect(styles.map(({ name }) => name)).toEqual(["Wanted", "Dear", "Cheap"]);
  });

  test("counts sizes and what people took, and leaves out what nobody said", () => {
    const [style] = demandByStyle([
      request({ size: "10" }),
      request({ size: "9.5" }),
      request({ size: "9.5", outcome: "bought_other", boughtInstead: "Samba" }),
      request({ size: null, outcome: "bought_other" }),
    ]);
    expect(style.sizes).toEqual([
      { name: "9.5", count: 2 },
      { name: "10", count: 1 },
    ]);
    expect(style.instead).toEqual([{ name: "Samba", count: 1 }]);
    expect(style.totals.requests).toBe(4);
  });

  test("something not carried is one entry, however it was typed", () => {
    const styles = demandByStyle([
      request({ styleId: null, styleName: "On Cloud 6" }),
      request({ styleId: null, styleName: "on  cloud 6 " }),
    ]);
    expect(styles).toHaveLength(1);
    expect(styles[0]).toMatchObject({ name: "On Cloud 6", styleId: null });
  });
});

describe("buildDemandView", () => {
  const requests = [
    request({ day: TODAY, valueCents: 70_00 }),
    request({ day: addDays(TODAY, -1) }),
    request({ day: addDays(TODAY, -7) }),
    request({ day: addDays(TODAY, -8) }),
    request({ day: addDays(TODAY, -30) }),
    request({ day: addDays(TODAY, -31) }),
  ];

  test("the period is the finished days, and today is counted apart", () => {
    const week = buildDemandView(requests, "week", TODAY);
    expect(week.range).toEqual({ from: "2026-12-26", to: "2027-01-01" });
    expect(week.totals).toMatchObject({ requests: 2, valueCents: 300_00 });
    expect(week.today).toMatchObject({ requests: 1, valueCents: 70_00 });
    expect(week.styles[0].totals.requests).toBe(2);

    const month = buildDemandView(requests, "month", TODAY);
    expect(month.totals.requests).toBe(4);
  });

  test("the list has today's too, newest first", () => {
    const { list } = buildDemandView(requests, "week", TODAY);
    expect(list.map(({ day }) => day)).toEqual([
      TODAY,
      "2027-01-01",
      "2026-12-26",
    ]);
  });

  test.each(["week", "month"] as const)(
    "agrees with the card on Today for the same %s",
    (period) => {
      // What a nightly job would write for each finished day.
      const days = Array.from({ length: 60 }, (_, index) => {
        const day = addDays(TODAY, -index);
        const { requests: count, valueCents } = demandTotals(
          requests.filter((one) => one.day === day),
        );
        return {
          day,
          salesCents: 1,
          cogsCents: 0,
          missedDemandCents: valueCents ?? 0,
          missedDemandRequests: count,
        };
      });
      const card = buildKpis({
        period,
        today: TODAY,
        days,
        cash: null,
        grossMarginTargetPct: 48,
      }).missedDemand;
      const { totals } = buildDemandView(requests, period, TODAY);
      expect(card).toEqual({
        missedCents: totals.valueCents,
        requests: totals.requests,
      });
      expect(demandRange(period, TODAY)).toEqual(
        kpiRanges(period, TODAY).current,
      );
    },
  );
});

test("anything but the month in the address is the week", () => {
  expect(parseDemandPeriod("month")).toBe("month");
  expect(parseDemandPeriod("week")).toBe("week");
  expect(parseDemandPeriod("today")).toBe("week");
  expect(parseDemandPeriod(null)).toBe("week");
});

test("findStyle only takes a whole name", () => {
  const styles = [{ name: "Adidas Samba OG" }, { name: "Kids' Snow Boots" }];
  expect(findStyle(styles, " adidas  samba og ")).toBe(styles[0]);
  expect(findStyle(styles, "Samba")).toBeNull();
  expect(findStyle(styles, "")).toBeNull();
});

test("a request logged in the app counts in the daily numbers too", () => {
  const stored = (day: string) => ({
    day,
    salesCents: 5_000_00,
    cogsCents: 2_000_00,
    missedDemandCents: 999_00,
    missedDemandRequests: 9,
  });
  const yesterday = addDays(TODAY, -1);
  const quiet = addDays(TODAY, -2);
  const old = addDays(TODAY, -31);
  const counted = countRequestsInto(
    [stored(yesterday), stored(quiet), stored(old)],
    [
      request({ day: yesterday, valueCents: 150_00 }),
      request({ day: yesterday, valueCents: null }),
      request({ day: TODAY, valueCents: 70_00 }),
    ],
    TODAY,
  );
  expect(counted).toEqual([
    // The one without a price is a request, and adds no dollars.
    {
      ...stored(yesterday),
      missedDemandCents: 150_00,
      missedDemandRequests: 2,
    },
    { ...stored(quiet), missedDemandCents: 0, missedDemandRequests: 0 },
    // Too old to have been read, so the stored count stands.
    stored(old),
  ]);
});
