import { describe, expect, test } from "vitest";
import { coverageForWeek } from "../domain/coverage";
import {
  averageHourlyRateCents,
  shiftCostCents,
  summarizeLabor,
  weeklyPaidMinutes,
} from "../domain/labor";
import type {
  AvailabilityWindow,
  ForecastHour,
  HourlyRates,
  ScheduleEmployee,
  ScheduleShift,
  StoreScheduleSettings,
  TimeOffRange,
} from "../domain/schedule-types";
import { checkAllShifts, checkShift } from "../domain/shift-checks";
import { paidMinutes, shiftsInWeek } from "../domain/shifts";
import { weekDays } from "../time/calendar-day";
import { dayBounds, weekBounds, zonedTimeToUtc } from "../time/zoned";
import { demoStores } from "./accounts";
import {
  buildDemoSchedule,
  demoEmployees,
  demoWeeks,
  type DemoEmployeeKey,
  type DemoSchedule,
  type DemoStoreFacts,
} from "./schedule";

// Runs the schedule rules over the seeded demo week. The expected numbers were
// worked out by hand from the week template, the pay rates and the forecast in
// docs/04-phase-1.md, never by running the code. Each one shows its sum, so it
// can be checked with a calculator.

// ---------------------------------------------------------------------------
// The two stores, from the spec
// ---------------------------------------------------------------------------

const openingHours = (
  [opensAt, closesAt]: [string, string],
  [sundayOpensAt, sundayClosesAt]: [string, string],
) => [
  {
    weekday: 0,
    opensAt: sundayOpensAt,
    closesAt: sundayClosesAt,
    isClosed: false,
  },
  ...[1, 2, 3, 4, 5, 6].map((weekday) => ({
    weekday,
    opensAt,
    closesAt,
    isClosed: false,
  })),
];

const northside: DemoStoreFacts = {
  storeId: demoStores.northside.storeId,
  timeZone: "America/New_York",
  weekStartsOn: 1,
  openingHours: openingHours(["10:00", "20:00"], ["11:00", "18:00"]),
};
const northsideSettings: StoreScheduleSettings = {
  timeZone: northside.timeZone,
  weekStartsOn: northside.weekStartsOn,
  minStaffOnFloor: 1,
  transactionsPerStaffHour: 4,
  overtimeWeeklyHours: 40,
  minRestHours: 10,
};

const lakeshore: DemoStoreFacts = {
  storeId: demoStores.lakeshore.storeId,
  timeZone: "America/Chicago",
  weekStartsOn: 1,
  openingHours: openingHours(["10:00", "19:00"], ["12:00", "17:00"]),
};
const lakeshoreSettings: StoreScheduleSettings = {
  timeZone: lakeshore.timeZone,
  weekStartsOn: lakeshore.weekStartsOn,
  minStaffOnFloor: 1,
  transactionsPerStaffHour: 5,
  overtimeWeeklyHours: 40,
  minRestHours: 10,
};

// ---------------------------------------------------------------------------
// Database rows into the shapes the rules work on
// ---------------------------------------------------------------------------

const toShifts = (built: DemoSchedule): ScheduleShift[] =>
  built.shifts.map((row, index) => ({
    id: `shift-${index}`,
    employeeId: row.employee_id,
    startsAt: new Date(row.starts_at),
    endsAt: new Date(row.ends_at),
    breakMinutes: row.break_minutes,
  }));

const toEmployees = (built: DemoSchedule): ScheduleEmployee[] =>
  built.employees.map((row) => ({
    id: row.id,
    isActive: row.is_active,
    maxWeeklyHours: row.max_weekly_hours,
  }));

const toRates = (built: DemoSchedule): HourlyRates =>
  Object.fromEntries(
    built.pay.map((row) => [row.employee_id, row.hourly_rate_cents]),
  );

const toAvailability = (built: DemoSchedule): AvailabilityWindow[] =>
  built.availability.map((row) => ({
    employeeId: row.employee_id,
    weekday: row.weekday,
    from: row.available_from,
    to: row.available_to,
  }));

const toTimeOff = (built: DemoSchedule): TimeOffRange[] =>
  built.timeOff.map((row) => ({
    employeeId: row.employee_id,
    startsOn: row.starts_on,
    endsOn: row.ends_on,
  }));

const toForecast = (built: DemoSchedule): ForecastHour[] =>
  built.forecast.map((row) => ({
    hourStart: new Date(row.hour_start),
    expectedTransactions: row.expected_transactions,
    expectedSalesCents: row.expected_sales_cents,
    baselineTransactions: row.baseline_transactions,
  }));

// ---------------------------------------------------------------------------
// The hand calculation
// ---------------------------------------------------------------------------

// Paid minutes of one shift:
//   8 hours less a 30-minute break = 7.5 h = 450
//   7 hours (Sunday) less a 30-minute break = 6.5 h = 390
//   4 hours, no break = 240
//
// Forecast sales are the day's sales times $95.

/** Monday to Sunday of this week. */
const DAYS = [
  // Mon: Priya 450 + Marcus 450 + Sam 240 = 1140 min
  //   $157.50 + $127.50 + $72 = $357. 50 x $95 = $4,750. 357 / 4750 = 7.5158%
  { minutes: 1140, cost: 35700, shifts: 3, sales: 475000, pct: 7.5158 },
  // Tue: Priya 450 + Diego 450 + Sam 240 = 1140 min
  //   $157.50 + $127.50 + $72 = $357. 50 x $95 = $4,750. 357 / 4750 = 7.5158%
  { minutes: 1140, cost: 35700, shifts: 3, sales: 475000, pct: 7.5158 },
  // Wed: Diego 450 + Lena 240 + Marcus 450 + Sam 240 = 1380 min
  //   $127.50 + $64 + $127.50 + $72 = $391. 391 / 4750 = 8.2316%
  { minutes: 1380, cost: 39100, shifts: 4, sales: 475000, pct: 8.2316 },
  // Thu: Priya 450 + Lena 240 + Marcus 450 + Sam 240 = 1380 min
  //   $157.50 + $64 + $127.50 + $72 = $421. 421 / 4750 = 8.8632%
  { minutes: 1380, cost: 42100, shifts: 4, sales: 475000, pct: 8.8632 },
  // Fri: Priya 450 + Lena 240 + Diego 450 + Aisha 240 = 1380 min
  //   $157.50 + $64 + $127.50 + $64 = $413. 54 x $95 = $5,130. = 8.0507%
  { minutes: 1380, cost: 41300, shifts: 4, sales: 513000, pct: 8.0507 },
  // Sat: Priya 450 + Diego 450 + Marcus 450 + Aisha 240 = 1590 min
  //   $157.50 + $127.50 + $127.50 + $64 = $476.50. 98 x $95 = $9,310. = 5.1182%
  { minutes: 1590, cost: 47650, shifts: 4, sales: 931000, pct: 5.1182 },
  // Sun: Lena 390 + Aisha 390 = 780 min
  //   $104 + $104 = $208. 52 x $95 = $4,940. 208 / 4940 = 4.2105%
  { minutes: 780, cost: 20800, shifts: 2, sales: 494000, pct: 4.2105 },
];

// 1140 + 1140 + 1380 + 1380 + 1380 + 1590 + 780 = 8790 min = 146.5 h
const WEEK_MINUTES = 8790;
// 357 + 357 + 391 + 421 + 413 + 476.50 + 208 = $2,623.50
const WEEK_COST = 262350;
// 3 + 3 + 4 + 4 + 4 + 4 + 2
const WEEK_SHIFTS = 24;
// 50 x 4 + 54 + 98 + 52 = 404 sales x $95 = $38,380
const THIS_WEEK_SALES = 3838000;
// 2623.50 / 38380
const THIS_WEEK_PCT = 6.8356;
// A normal Saturday has 71 sales: 404 - 98 + 71 = 377 x $95 = $35,815
const NORMAL_WEEK_SALES = 3581500;
// 2623.50 / 35815
const LAST_WEEK_PCT = 7.3251;

const PAID_MINUTES_BY_PERSON = {
  // Mon, Tue, Thu, Fri, Sat: 5 x 450 = 37.5 h. x $21 = $787.50
  [demoEmployees.priya.id]: 2250,
  // Tue, Wed, Fri, Sat: 4 x 450 = 30 h. x $17 = $510
  [demoEmployees.diego.id]: 1800,
  // Mon, Wed, Thu, Sat: 4 x 450 = 30 h. x $17 = $510
  [demoEmployees.marcus.id]: 1800,
  // Mon, Tue, Wed, Thu: 4 x 240 = 16 h. x $18 = $288
  [demoEmployees.sam.id]: 960,
  // Wed, Thu, Fri: 3 x 240, and Sun 390 = 18.5 h. x $16 = $296
  [demoEmployees.lena.id]: 1110,
  // Fri 240, Sat 240, Sun 390 = 14.5 h. x $16 = $232
  [demoEmployees.aisha.id]: 870,
};

// (2100 + 1700 + 1700 + 1800 + 1600 + 1600) / 6 = 10500 / 6
const AVERAGE_RATE = 1750;

// 6 days x 10 hours + Sunday's 7 hours
const OPEN_HOURS_A_WEEK = 67;

// ---------------------------------------------------------------------------

describe.each([
  ["a Monday", "2026-12-21"],
  ["a Wednesday", "2026-12-23"],
  ["a Friday", "2026-12-25"],
  // "This week" is the one that starts the next Monday.
  ["a Saturday", "2026-12-26"],
  ["a Sunday", "2026-12-27"],
  // The clocks change on the Sunday of "this week".
  ["the week the clocks go forward", "2027-03-10"],
  ["the week the clocks go back", "2027-11-03"],
])("the seeded week, seeded on %s (%s)", (_name, seedDay) => {
  const { timeZone } = northside;
  const { lastWeekStart, thisWeekStart, emptyWeekStart, storySaturday } =
    demoWeeks(seedDay, 1);

  const built = buildDemoSchedule("northside", seedDay, northside);
  const shifts = toShifts(built);
  const employees = toEmployees(built);
  const rates = toRates(built);
  const availability = toAvailability(built);
  const timeOff = toTimeOff(built);
  const forecastHours = toForecast(built);

  const laborIn = (period: { start: Date; end: Date }) =>
    summarizeLabor({ shifts, employees, rates, forecastHours, period });
  const laborInWeek = (weekStart: string) =>
    laborIn(weekBounds(weekStart, timeZone));
  const laborOnEachDay = () =>
    weekDays(thisWeekStart).map((day) => laborIn(dayBounds(day, timeZone)));

  const coverageOf = (weekStart: string, withShifts = shifts) =>
    coverageForWeek({
      weekStart,
      settings: northsideSettings,
      openingHours: northside.openingHours,
      forecastHours,
      shifts: withShifts,
    });

  describe("hours, cost and labor percentage", () => {
    test("this week: 146.5 hours, $2,623.50, 6.8% of sales", () => {
      expect(laborInWeek(thisWeekStart)).toEqual({
        paidMinutes: WEEK_MINUTES,
        costCents: WEEK_COST,
        shiftCount: WEEK_SHIFTS,
        openShiftCount: 0,
        unpricedShiftCount: 0,
        forecastSalesCents: THIS_WEEK_SALES,
        laborPct: expect.closeTo(THIS_WEEK_PCT, 3),
      });
    });

    test("each day of this week", () => {
      expect(laborOnEachDay()).toEqual(
        DAYS.map((day) => ({
          paidMinutes: day.minutes,
          costCents: day.cost,
          shiftCount: day.shifts,
          openShiftCount: 0,
          unpricedShiftCount: 0,
          forecastSalesCents: day.sales,
          laborPct: expect.closeTo(day.pct, 3),
        })),
      );
      // The big Saturday is the sixth day of a week that starts on Monday.
      expect(weekDays(thisWeekStart)[5]).toBe(storySaturday);
    });

    test("the seven days add up to the week", () => {
      const days = laborOnEachDay();
      const week = laborInWeek(thisWeekStart);
      const total = (pick: (day: (typeof days)[number]) => number | null) =>
        days.reduce((sum, day) => sum + (pick(day) ?? 0), 0);
      expect(total((day) => day.paidMinutes)).toBe(week.paidMinutes);
      expect(total((day) => day.costCents)).toBe(week.costCents);
      expect(total((day) => day.shiftCount)).toBe(week.shiftCount);
      expect(total((day) => day.forecastSalesCents)).toBe(
        week.forecastSalesCents,
      );
    });

    test("last week: the same shifts against a normal Saturday, 7.3%", () => {
      expect(laborInWeek(lastWeekStart)).toEqual({
        paidMinutes: WEEK_MINUTES,
        costCents: WEEK_COST,
        shiftCount: WEEK_SHIFTS,
        openShiftCount: 0,
        unpricedShiftCount: 0,
        forecastSalesCents: NORMAL_WEEK_SALES,
        laborPct: expect.closeTo(LAST_WEEK_PCT, 3),
      });
    });

    test("the empty week: a forecast but no shifts, so 0%", () => {
      expect(laborInWeek(emptyWeekStart)).toEqual({
        paidMinutes: 0,
        costCents: 0,
        shiftCount: 0,
        openShiftCount: 0,
        unpricedShiftCount: 0,
        forecastSalesCents: NORMAL_WEEK_SALES,
        laborPct: 0,
      });
    });

    test("paid hours per person", () => {
      for (const weekStart of [lastWeekStart, thisWeekStart]) {
        expect(weeklyPaidMinutes(shifts, weekStart, northsideSettings)).toEqual(
          PAID_MINUTES_BY_PERSON,
        );
      }
      expect(
        weeklyPaidMinutes(shifts, emptyWeekStart, northsideSettings),
      ).toEqual({});
    });

    test("the average rate, which an open shift would cost, is $17.50", () => {
      expect(averageHourlyRateCents(employees, rates)).toBe(AVERAGE_RATE);
    });
  });

  describe("coverage", () => {
    /** Every hour that is short of people, in any week. */
    const shortHours = (week: ReturnType<typeof coverageOf>) =>
      week.flatMap(({ day, hours }) =>
        hours
          .filter((hour) => hour.short > 0)
          .map((hour) => `${day} ${hour.time} short ${hour.short}`),
      );

    test("this week is short only on the story Saturday, by 1 person from 12 to 4 PM", () => {
      const week = coverageOf(thisWeekStart);
      const saturdayNoon = {
        start: zonedTimeToUtc(storySaturday, "12:00", timeZone),
        end: zonedTimeToUtc(storySaturday, "16:00", timeZone),
        startTime: "12:00",
        endTime: "16:00",
        hours: 4,
        missingStaffHours: 4,
        peakShort: 1,
      };
      expect(week.map(({ day, runs, gaps }) => ({ day, runs, gaps }))).toEqual(
        weekDays(thisWeekStart).map((day) => {
          const runs = day === storySaturday ? [saturdayNoon] : [];
          return { day, runs, gaps: runs };
        }),
      );
      expect(shortHours(week)).toEqual([
        `${storySaturday} 12:00 short 1`,
        `${storySaturday} 13:00 short 1`,
        `${storySaturday} 14:00 short 1`,
        `${storySaturday} 15:00 short 1`,
      ]);
    });

    test("the story Saturday's needed and scheduled rows match the spec", () => {
      const saturday = coverageOf(thisWeekStart).find(
        ({ day }) => day === storySaturday,
      );
      // Expected sales 6 8 13 14 14 13 11 9 6 4, divided by 4 and rounded up.
      expect(saturday?.hours.map((hour) => hour.needed)).toEqual([
        2, 2, 4, 4, 4, 4, 3, 3, 2, 1,
      ]);
      // Priya and Diego 10 to 6, Marcus 12 to 8, Aisha 4 to 8.
      expect(saturday?.hours.map((hour) => hour.scheduled)).toEqual([
        2, 2, 3, 3, 3, 3, 4, 4, 2, 2,
      ]);
    });

    test("last week has no shortfall at all", () => {
      const week = coverageOf(lastWeekStart);
      expect(shortHours(week)).toEqual([]);
      expect(week.flatMap(({ runs }) => runs)).toEqual([]);
      expect(week.flatMap(({ gaps }) => gaps)).toEqual([]);
    });

    test("every open hour of both weeks has a forecast", () => {
      for (const weekStart of [lastWeekStart, thisWeekStart]) {
        const hours = coverageOf(weekStart).flatMap((day) => day.hours);
        expect(hours).toHaveLength(OPEN_HOURS_A_WEEK);
        expect(
          hours.filter((hour) => hour.expectedTransactions === null),
        ).toEqual([]);
      }
    });
  });

  test("none of the 48 seeded shifts has an error or a warning", () => {
    const results = checkAllShifts({
      shifts,
      employees,
      availability,
      timeOff,
      settings: northsideSettings,
      openingHours: northside.openingHours,
    });
    expect(Object.keys(results)).toHaveLength(48);
    expect(results).toEqual(
      Object.fromEntries(
        shifts.map(({ id }) => [id, { errors: [], warnings: [] }]),
      ),
    );
  });

  // Jambo will suggest this shift in a later milestone. These tests show that
  // the demo data leads to Sam and to nobody else.
  describe("one more person on the story Saturday, 12 to 4 PM", () => {
    const draftFor = (who: DemoEmployeeKey): ScheduleShift => ({
      id: "draft",
      employeeId: demoEmployees[who].id,
      startsAt: zonedTimeToUtc(storySaturday, "12:00", timeZone),
      endsAt: zonedTimeToUtc(storySaturday, "16:00", timeZone),
      breakMinutes: 0,
    });
    const checkDraftFor = (who: DemoEmployeeKey) => {
      const { id } = demoEmployees[who];
      const employee = employees.find((person) => person.id === id);
      if (!employee) throw new Error(`${who} is not in the seeded data`);
      const isTheirs = (row: { employeeId: string | null }) =>
        row.employeeId === id;
      return checkShift(draftFor(who), {
        settings: northsideSettings,
        openingHours: northside.openingHours,
        employee,
        employeeShifts: shifts.filter(isTheirs),
        availability: availability.filter(isTheirs),
        timeOff: timeOff.filter(isTheirs),
      });
    };

    test("Sam can take it with no errors and no warnings", () => {
      expect(checkDraftFor("sam")).toEqual({ errors: [], warnings: [] });
    });

    test("it brings Sam to 20 hours, under his 24", () => {
      const minutes = weeklyPaidMinutes(
        [...shifts, draftFor("sam")],
        thisWeekStart,
        northsideSettings,
      );
      // 16 h + 4 h = 20 h = 1200 min
      expect(minutes[demoEmployees.sam.id]).toBe(1200);
      const sam = employees.find(({ id }) => id === demoEmployees.sam.id);
      expect(sam?.maxWeeklyHours).toBe(24);
    });

    test("it closes the gap, and leaves no shortfall in the week", () => {
      const week = coverageOf(thisWeekStart, [...shifts, draftFor("sam")]);
      expect(week.flatMap(({ runs }) => runs)).toEqual([]);
      const saturday = week.find(({ day }) => day === storySaturday);
      expect(saturday?.hours.map((hour) => hour.scheduled)).toEqual([
        2, 2, 4, 4, 4, 4, 4, 4, 2, 2,
      ]);
    });

    test("it costs $72", () => {
      // 4 h x $18
      expect(
        shiftCostCents(
          paidMinutes(draftFor("sam")),
          rates[demoEmployees.sam.id],
        ),
      ).toBe(7200);
    });

    test("nobody else can take it cleanly", () => {
      // Works 10 to 6 that day. It would also make 37.5 + 4 = 41.5 hours, over
      // her own limit of 40 and over the store's overtime threshold of 40.
      expect(checkDraftFor("priya")).toEqual({
        errors: ["overlap"],
        warnings: ["over_max_hours", "overtime"],
      });
      // Works 10 to 6 that day. 30 + 4 = 34 hours is within his 36.
      expect(checkDraftFor("diego")).toEqual({
        errors: ["overlap"],
        warnings: [],
      });
      // Works 12 to 8 that day. 30 + 4 = 34 hours is over his 32.
      expect(checkDraftFor("marcus")).toEqual({
        errors: ["overlap"],
        warnings: ["over_max_hours"],
      });
      // Already works that day, from 4 PM. The two shifts touch, which is not
      // an overlap, but it leaves 0 hours of rest between them.
      expect(checkDraftFor("aisha")).toEqual({
        errors: [],
        warnings: ["short_rest"],
      });
      // Not available on Saturdays. 18.5 + 4 = 22.5 hours is also over her 20.
      expect(checkDraftFor("lena")).toEqual({
        errors: [],
        warnings: ["outside_availability", "over_max_hours"],
      });
    });
  });

  test("Lakeshore's 7 shifts have no blocking errors", () => {
    const other = buildDemoSchedule("lakeshore", seedDay, lakeshore);
    const otherShifts = toShifts(other);
    expect(
      shiftsInWeek(otherShifts, thisWeekStart, lakeshoreSettings),
    ).toHaveLength(7);
    const results = checkAllShifts({
      shifts: otherShifts,
      employees: toEmployees(other),
      availability: toAvailability(other),
      timeOff: toTimeOff(other),
      settings: lakeshoreSettings,
      openingHours: lakeshore.openingHours,
    });
    expect(Object.values(results).map(({ errors }) => errors)).toEqual(
      Array.from({ length: 7 }, () => []),
    );
  });
});
