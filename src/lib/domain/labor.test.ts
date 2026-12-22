import { describe, expect, test } from "vitest";
import {
  averageHourlyRateCents,
  shiftCostCents,
  summarizeLabor,
  weeklyPaidMinutes,
} from "@/lib/domain/labor";
import type { ForecastHour, ScheduleShift } from "@/lib/domain/schedule-types";
import { dayBounds, weekBounds, zonedTimeToUtc } from "@/lib/time/zoned";

const NEW_YORK = "America/New_York";
const SATURDAY = "2026-12-26";

function shift(
  employeeId: string | null,
  day: string,
  from: string,
  to: string,
  breakMinutes = 0,
): ScheduleShift {
  return {
    id: `${employeeId} ${day} ${from}`,
    employeeId,
    startsAt: zonedTimeToUtc(day, from, NEW_YORK),
    endsAt: zonedTimeToUtc(day, to, NEW_YORK),
    breakMinutes,
  };
}

function forecast(
  day: string,
  time: string,
  expectedSalesCents: number,
): ForecastHour {
  return {
    hourStart: zonedTimeToUtc(day, time, NEW_YORK),
    expectedTransactions: 1,
    expectedSalesCents,
    baselineTransactions: 1,
  };
}

const active = (id: string) => ({ id, isActive: true });
const inactive = (id: string) => ({ id, isActive: false });

describe("shiftCostCents", () => {
  test.each([
    [450, 2100, 15750],
    [50, 1700, 1417], // 1416.67 rounds up
    [10, 1503, 251], // 250.5: exactly half a cent rounds up
    [30, 1701, 851], // 850.5
    [10, 1502, 250], // 250.33 rounds down
    [0, 1700, 0],
    [450, 0, 0],
  ])("%i minutes at %i cents an hour costs %i", (minutes, rate, cost) => {
    expect(shiftCostCents(minutes, rate)).toBe(cost);
  });

  test("half a cent still rounds up when the rate is an average", () => {
    // Three rates that add up to 6146: 3.75 hours × 6146 ÷ 3 is exactly 7682.5,
    // but the computer gets 7682.499999999999.
    expect(shiftCostCents(225, 6146 / 3)).toBe(7683);
  });
});

describe("averageHourlyRateCents", () => {
  test("is the plain average, not rounded", () => {
    const team = [active("a"), active("b"), active("c")];
    const rates = { a: 1700, b: 1700, c: 1800 };
    expect(averageHourlyRateCents(team, rates)).toBeCloseTo(1733.3333, 4);
  });

  test("leaves out inactive people and people without a rate", () => {
    const team = [active("a"), active("b"), inactive("c"), active("no rate")];
    const rates = { a: 1700, b: 2100, c: 9900, "not on the team": 9900 };
    expect(averageHourlyRateCents(team, rates)).toBe(1900);
  });

  test("a rate of 0 is a rate", () => {
    const team = [active("a"), active("b")];
    expect(averageHourlyRateCents(team, { a: 0, b: 2000 })).toBe(1000);
  });

  test("is null when nobody active has a rate", () => {
    expect(averageHourlyRateCents([], { a: 1700 })).toBeNull();
    expect(averageHourlyRateCents([active("a")], {})).toBeNull();
    expect(averageHourlyRateCents([inactive("a")], { a: 1700 })).toBeNull();
  });
});

test("weeklyPaidMinutes adds up each person's shifts that start in the week", () => {
  const shifts = [
    shift("priya", "2026-12-20", "11:00", "18:00"), // the Sunday before
    shift("priya", "2026-12-21", "10:00", "18:00", 30),
    shift("priya", "2026-12-27", "11:00", "18:00", 30),
    shift("diego", SATURDAY, "12:00", "16:00"),
    shift("priya", "2026-12-28", "10:00", "18:00"), // the Monday after
    shift(null, SATURDAY, "12:00", "16:00"),
  ];
  const settings = { timeZone: NEW_YORK };
  expect(weeklyPaidMinutes(shifts, "2026-12-21", settings)).toEqual({
    priya: 450 + 390,
    diego: 240,
  });
});

describe("summarizeLabor", () => {
  const employees = [active("priya"), active("diego"), active("lena")];
  const rates = { priya: 2100, diego: 1700, lena: 1600 };
  const saturday = dayBounds(SATURDAY, NEW_YORK);

  test("adds up hours, cost and labor percentage for a day", () => {
    const summary = summarizeLabor({
      shifts: [
        shift("priya", SATURDAY, "10:00", "18:00", 30), // 450 min, 15750
        shift("diego", SATURDAY, "12:00", "16:00"), // 240 min, 6800
        shift(null, SATURDAY, "16:00", "20:00"), // 240 min at 1800, 7200
      ],
      employees,
      rates,
      forecastHours: [
        forecast(SATURDAY, "10:00", 200_000),
        forecast(SATURDAY, "11:00", 225_000),
      ],
      period: saturday,
    });
    expect(summary).toEqual({
      paidMinutes: 930,
      costCents: 29750,
      shiftCount: 3,
      openShiftCount: 1,
      unpricedShiftCount: 0,
      forecastSalesCents: 425_000,
      laborPct: 7,
    });
  });

  test("the percentage is not rounded", () => {
    const { laborPct } = summarizeLabor({
      shifts: [shift("diego", SATURDAY, "12:00", "16:00")], // 6800
      employees,
      rates,
      forecastHours: [forecast(SATURDAY, "12:00", 99_000)],
      period: saturday,
    });
    expect(laborPct).toBeCloseTo(6.868687, 6);
  });

  test("counts what starts in the period: the start counts, the end does not", () => {
    const summary = summarizeLabor({
      shifts: [
        shift("diego", "2026-12-25", "23:59", "24:00"),
        shift("diego", SATURDAY, "00:00", "01:00"),
        shift("diego", SATURDAY, "23:00", "24:00"),
        shift("diego", "2026-12-27", "00:00", "01:00"),
      ],
      employees,
      rates,
      forecastHours: [
        forecast("2026-12-25", "23:00", 1),
        forecast(SATURDAY, "00:00", 20),
        forecast(SATURDAY, "23:00", 300),
        forecast("2026-12-27", "00:00", 4000),
      ],
      period: saturday,
    });
    expect(summary.shiftCount).toBe(2);
    expect(summary.paidMinutes).toBe(120);
    expect(summary.forecastSalesCents).toBe(320);
  });

  test("rounds each shift, so the days add up to the week", () => {
    // Each shift costs 850.5 cents, which rounds to 851. Rounding only the
    // total would give 1701 for the week and 851 for each of the two days.
    const input = {
      shifts: [
        shift("sam", "2026-12-25", "10:00", "10:30"),
        shift("sam", SATURDAY, "10:00", "10:30"),
      ],
      employees: [active("sam")],
      rates: { sam: 1701 },
      forecastHours: [],
    };
    const costIn = (period: { start: Date; end: Date }) =>
      summarizeLabor({ ...input, period }).costCents;
    expect(costIn(dayBounds("2026-12-25", NEW_YORK))).toBe(851);
    expect(costIn(saturday)).toBe(851);
    expect(costIn(weekBounds("2026-12-21", NEW_YORK))).toBe(1702);
  });

  test("the cost of an open shift is rounded once, after multiplying", () => {
    // The average is 1733.33. 7.5 hours of it is 13000, while 7.5 hours of the
    // rounded 1733 would be 12998.
    const { costCents } = summarizeLabor({
      shifts: [shift(null, SATURDAY, "10:00", "18:00", 30)],
      employees,
      rates: { priya: 1700, diego: 1700, lena: 1800 },
      forecastHours: [],
      period: saturday,
    });
    expect(costCents).toBe(13000);
  });

  test("counts shifts it cannot price instead of guessing", () => {
    const shifts = [
      shift("priya", SATURDAY, "10:00", "18:00"),
      shift("diego", SATURDAY, "10:00", "18:00"),
      shift(null, SATURDAY, "10:00", "18:00"),
    ];
    const input = { shifts, employees, forecastHours: [], period: saturday };

    // One missing rate: the other two cost 8 × 1700 each.
    const oneMissing = summarizeLabor({ ...input, rates: { diego: 1700 } });
    expect(oneMissing.unpricedShiftCount).toBe(1);
    expect(oneMissing.costCents).toBe(13600 + 13600);

    // Pay is hidden from staff, so there are no rates at all.
    const hidden = summarizeLabor({ ...input, rates: {} });
    expect(hidden.unpricedShiftCount).toBe(3);
    expect(hidden.costCents).toBe(0);
    expect(hidden.paidMinutes).toBe(3 * 480);
  });

  test("a known rate of 0 is a price, not a missing one", () => {
    const { costCents, unpricedShiftCount } = summarizeLabor({
      shifts: [shift("intern", SATURDAY, "12:00", "16:00")],
      employees: [active("intern")],
      rates: { intern: 0 },
      forecastHours: [],
      period: saturday,
    });
    expect(costCents).toBe(0);
    expect(unpricedShiftCount).toBe(0);
  });

  test("a past shift of someone now inactive still costs their own rate", () => {
    const { costCents, unpricedShiftCount } = summarizeLabor({
      shifts: [shift("lena", SATURDAY, "12:00", "16:00")],
      employees: [inactive("lena")],
      rates,
      forecastHours: [],
      period: saturday,
    });
    expect(costCents).toBe(6400);
    expect(unpricedShiftCount).toBe(0);
  });

  test("without a forecast there is no percentage", () => {
    const input = {
      shifts: [shift("diego", SATURDAY, "12:00", "16:00")],
      employees,
      rates,
      period: saturday,
    };
    const none = summarizeLabor({
      ...input,
      forecastHours: [forecast("2026-12-27", "11:00", 90_000)],
    });
    expect(none.costCents).toBe(6800);
    expect(none.forecastSalesCents).toBeNull();
    expect(none.laborPct).toBeNull();

    const zero = summarizeLabor({
      ...input,
      forecastHours: [forecast(SATURDAY, "11:00", 0)],
    });
    expect(zero.forecastSalesCents).toBe(0);
    expect(zero.laborPct).toBeNull();
  });

  test("an empty period is all zeros", () => {
    expect(
      summarizeLabor({
        shifts: [],
        employees,
        rates,
        forecastHours: [],
        period: saturday,
      }),
    ).toEqual({
      paidMinutes: 0,
      costCents: 0,
      shiftCount: 0,
      openShiftCount: 0,
      unpricedShiftCount: 0,
      forecastSalesCents: null,
      laborPct: null,
    });
  });
});
