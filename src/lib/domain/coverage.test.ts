import { describe, expect, test } from "vitest";
import {
  coverageForDay,
  coverageForWeek,
  findGaps,
  shortfallRuns,
  staffNeeded,
  staffScheduled,
} from "@/lib/domain/coverage";
import type {
  ForecastHour,
  OpeningHours,
  ScheduleShift,
} from "@/lib/domain/schedule-types";
import { zonedTimeToUtc } from "@/lib/time/zoned";

const NEW_YORK = "America/New_York";
const SATURDAY = "2026-12-26";
const settings = {
  timeZone: NEW_YORK,
  minStaffOnFloor: 1,
  transactionsPerStaffHour: 4,
};

const at = (day: string, time: string) => zonedTimeToUtc(day, time, NEW_YORK);

function open(
  weekday: number,
  opensAt = "10:00:00",
  closesAt = "20:00:00",
): OpeningHours {
  return { weekday, opensAt, closesAt, isClosed: false };
}
const everyDay = [0, 1, 2, 3, 4, 5, 6].map((weekday) => open(weekday));

function shift(
  day: string,
  from: string,
  to: string,
  employeeId: string | null = "someone",
): ScheduleShift {
  return {
    id: `${employeeId} ${day} ${from}`,
    employeeId,
    startsAt: at(day, from),
    endsAt: at(day, to),
    breakMinutes: 0,
  };
}

/** One forecast hour per number, starting at `firstHour` o'clock. */
function forecast(
  day: string,
  firstHour: number,
  expected: number[],
): ForecastHour[] {
  return expected.map((expectedTransactions, index) => ({
    hourStart: at(day, `${String(firstHour + index).padStart(2, "0")}:00`),
    expectedTransactions,
    expectedSalesCents: expectedTransactions * 9500,
    baselineTransactions: expectedTransactions,
  }));
}

// The demo store's Saturday, from docs/04-phase-1.md.
const saturdayForecast = forecast(
  SATURDAY,
  10,
  [6, 8, 13, 14, 14, 13, 11, 9, 6, 4],
);
const saturdayShifts = [
  shift(SATURDAY, "10:00", "18:00", "priya"),
  shift(SATURDAY, "10:00", "18:00", "diego"),
  shift(SATURDAY, "12:00", "20:00", "marcus"),
  shift(SATURDAY, "16:00", "20:00", "aisha"),
];
const saturday = {
  day: SATURDAY,
  settings,
  openingHours: everyDay,
  forecastHours: saturdayForecast,
  shifts: saturdayShifts,
};

describe("staffNeeded", () => {
  test.each([
    [12, 3], // exactly 3 people's worth
    [12.01, 4], // a little more takes a fourth
    [13, 4],
    [0.5, 1],
  ])("%d expected sales at 4 an hour need %i", (expected, needed) => {
    expect(staffNeeded(expected, settings, true)).toBe(needed);
  });

  test("computer rounding does not add a person", () => {
    // 2.1 ÷ 0.7 is exactly 3, but the computer gets 3.0000000000000004.
    const slow = { minStaffOnFloor: 1, transactionsPerStaffHour: 0.7 };
    expect(staffNeeded(2.1, slow, true)).toBe(3);
  });

  test("the minimum on the floor wins over a low forecast", () => {
    const atLeastTwo = { ...settings, minStaffOnFloor: 2 };
    expect(staffNeeded(0, atLeastTwo, true)).toBe(2);
    expect(staffNeeded(4, atLeastTwo, true)).toBe(2);
    expect(staffNeeded(9, atLeastTwo, true)).toBe(3);
  });

  test("without a forecast it is the minimum on the floor", () => {
    expect(staffNeeded(null, { ...settings, minStaffOnFloor: 2 }, true)).toBe(
      2,
    );
  });

  test("nobody is needed when the store is closed", () => {
    expect(staffNeeded(40, settings, false)).toBe(0);
    expect(staffNeeded(null, settings, false)).toBe(0);
  });
});

describe("staffScheduled", () => {
  const noon = { start: at(SATURDAY, "12:00"), end: at(SATURDAY, "13:00") };

  test.each([
    ["exactly the hour", "12:00", "13:00", 1],
    ["more than the hour", "10:00", "18:00", 1],
    ["all but the first 15 minutes", "12:15", "18:00", 0],
    ["all but the last 15 minutes", "10:00", "12:45", 0],
    ["the hour before", "11:00", "12:00", 0],
  ])("a shift over %s", (_, from, to, expected) => {
    expect(staffScheduled([shift(SATURDAY, from, to)], noon)).toBe(expected);
  });

  test("an open shift does not count", () => {
    const shifts = [
      shift(SATURDAY, "10:00", "18:00", null),
      shift(SATURDAY, "10:00", "18:00", "priya"),
    ];
    expect(staffScheduled(shifts, noon)).toBe(1);
  });

  test("breaks are ignored", () => {
    const withBreak = {
      ...shift(SATURDAY, "10:00", "18:00"),
      breakMinutes: 60,
    };
    expect(staffScheduled([withBreak], noon)).toBe(1);
  });
});

describe("coverageForDay", () => {
  test("matches the table in the spec for the demo Saturday", () => {
    const hours = coverageForDay(saturday);
    expect(hours.map((hour) => hour.time)).toEqual([
      "10:00",
      "11:00",
      "12:00",
      "13:00",
      "14:00",
      "15:00",
      "16:00",
      "17:00",
      "18:00",
      "19:00",
    ]);
    const column = (key: "needed" | "scheduled" | "short") =>
      hours.map((hour) => hour[key]);
    expect(column("needed")).toEqual([2, 2, 4, 4, 4, 4, 3, 3, 2, 1]);
    expect(column("scheduled")).toEqual([2, 2, 3, 3, 3, 3, 4, 4, 2, 2]);
    expect(column("short")).toEqual([0, 0, 1, 1, 1, 1, 0, 0, 0, 0]);
    expect(hours[2]).toEqual({
      start: new Date("2026-12-26T17:00:00Z"),
      end: new Date("2026-12-26T18:00:00Z"),
      time: "12:00",
      endTime: "13:00",
      expectedTransactions: 13,
      needed: 4,
      scheduled: 3,
      short: 1,
    });
  });

  test("an hour without a forecast needs the minimum on the floor", () => {
    const hours = coverageForDay({
      ...saturday,
      forecastHours: saturdayForecast.slice(0, 1),
      shifts: [],
    });
    expect(hours[0]).toMatchObject({ expectedTransactions: 6, needed: 2 });
    expect(hours[1]).toMatchObject({ expectedTransactions: null, needed: 1 });
  });

  test("a closed day has no hours", () => {
    const closed = { ...open(6), isClosed: true };
    const closedWithoutTimes = {
      weekday: 6,
      opensAt: null,
      closesAt: null,
      isClosed: true,
    };
    const on = (openingHours: OpeningHours[]) =>
      coverageForDay({ ...saturday, openingHours });
    expect(on([closed])).toEqual([]);
    expect(on([closedWithoutTimes])).toEqual([]);
    expect(on([open(5), open(0)])).toEqual([]); // no row for Saturday
  });

  test("in an hour the store is only partly open, only that part counts", () => {
    const hours = coverageForDay({
      ...saturday,
      openingHours: [open(6, "09:30", "17:30")],
      forecastHours: forecast(SATURDAY, 9, [8]),
      shifts: [
        shift(SATURDAY, "09:30", "17:30", "covers all open time"),
        shift(SATURDAY, "09:45", "17:15", "late in, early out"),
      ],
    });
    expect(hours).toHaveLength(9);
    // The entry is still the whole clock hour, which is how it finds its
    // forecast.
    expect(hours[0]).toMatchObject({
      time: "09:00",
      endTime: "10:00",
      expectedTransactions: 8,
      needed: 2,
      scheduled: 1,
    });
    expect(hours[1].scheduled).toBe(2);
    expect(hours[8]).toMatchObject({ time: "17:00", scheduled: 1 });
  });

  test.each([
    ["2027-03-14", "2027-03-14T14:00:00Z"],
    ["2027-11-07", "2027-11-07T15:00:00Z"],
  ])("%s, when the clocks change, has its ten hours", (day, tenAm) => {
    const hours = coverageForDay({
      day,
      settings,
      openingHours: everyDay,
      forecastHours: forecast(day, 10, [6, 8, 13]),
      shifts: [shift(day, "10:00", "18:00")],
    });
    expect(hours).toHaveLength(10);
    expect(hours[0]).toMatchObject({
      start: new Date(tenAm),
      time: "10:00",
      endTime: "11:00",
      expectedTransactions: 6,
    });
    expect(hours[2]).toMatchObject({ time: "12:00", expectedTransactions: 13 });
    expect(hours[9]).toMatchObject({ time: "19:00", endTime: "20:00" });
    expect(hours.map((hour) => hour.scheduled)).toEqual([
      1, 1, 1, 1, 1, 1, 1, 1, 0, 0,
    ]);
  });
});

describe("shortfallRuns and findGaps", () => {
  /** A day with nobody scheduled, so `short` is what the forecast needs. */
  function shortBy(short: number[]) {
    return coverageForDay({
      ...saturday,
      settings: { ...settings, minStaffOnFloor: 0 },
      forecastHours: forecast(
        SATURDAY,
        10,
        short.map((people) => people * 4),
      ),
      shifts: [],
    });
  }
  const spans = (runs: { startTime: string; endTime: string }[]) =>
    runs.map(({ startTime, endTime }) => `${startTime}-${endTime}`);

  test("the demo Saturday has one gap, 12 to 4 PM", () => {
    const hours = coverageForDay(saturday);
    const gap = {
      start: new Date("2026-12-26T17:00:00Z"),
      end: new Date("2026-12-26T21:00:00Z"),
      startTime: "12:00",
      endTime: "16:00",
      hours: 4,
      missingStaffHours: 4,
      peakShort: 1,
    };
    expect(findGaps(hours)).toEqual([gap]);
    expect(shortfallRuns(hours)).toEqual([gap]);
  });

  test("one short hour is a run but not a gap, and two are a gap", () => {
    const hours = shortBy([0, 1, 0, 1, 1, 0, 0, 0, 0, 0]);
    expect(spans(shortfallRuns(hours))).toEqual(["11:00-12:00", "13:00-15:00"]);
    expect(spans(findGaps(hours))).toEqual(["13:00-15:00"]);
  });

  test("two gaps in a day, with their sizes, up to closing time", () => {
    const gaps = findGaps(shortBy([1, 3, 0, 0, 0, 0, 0, 2, 1, 1]));
    expect(gaps).toMatchObject([
      {
        startTime: "10:00",
        endTime: "12:00",
        hours: 2,
        missingStaffHours: 4,
        peakShort: 3,
      },
      {
        startTime: "17:00",
        endTime: "20:00",
        hours: 3,
        missingStaffHours: 4,
        peakShort: 2,
      },
    ]);
  });

  test("short hours that are not back to back are separate runs", () => {
    const hours = shortBy([1, 1, 1, 1, 0, 0, 0, 0, 0, 0]);
    // Take 11:00 out, as if the store closed for that hour.
    const withBreak = hours.filter((hour) => hour.time !== "11:00");
    expect(spans(shortfallRuns(withBreak))).toEqual([
      "10:00-11:00",
      "12:00-14:00",
    ]);
  });

  test("a covered day and a closed day have none", () => {
    expect(shortfallRuns(shortBy([0, 0, 0]))).toEqual([]);
    expect(findGaps([])).toEqual([]);
  });
});

test("coverageForWeek gives the seven days with their hours and gaps", () => {
  const week = coverageForWeek({
    weekStart: "2026-12-21",
    settings: { ...settings, minStaffOnFloor: 0 },
    openingHours: everyDay.filter(({ weekday }) => weekday !== 0),
    forecastHours: [
      ...saturdayForecast,
      ...forecast("2026-12-22", 10, [0, 4, 0]),
    ],
    shifts: saturdayShifts,
  });
  expect(week.map(({ day }) => day)).toEqual([
    "2026-12-21",
    "2026-12-22",
    "2026-12-23",
    "2026-12-24",
    "2026-12-25",
    "2026-12-26",
    "2026-12-27",
  ]);
  expect(week.map(({ hours }) => hours.length)).toEqual([
    10, 10, 10, 10, 10, 10, 0,
  ]);
  expect(week.map(({ runs }) => runs.length)).toEqual([0, 1, 0, 0, 0, 1, 0]);
  expect(week.map(({ gaps }) => gaps.length)).toEqual([0, 0, 0, 0, 0, 1, 0]);
  expect(week[5].gaps[0]).toMatchObject({
    startTime: "12:00",
    endTime: "16:00",
  });
});
