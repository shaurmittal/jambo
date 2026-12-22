import { describe, expect, test } from "vitest";
import type { ScheduleShift } from "@/lib/domain/schedule-types";
import {
  defaultBreakMinutes,
  paidMinutes,
  shiftDay,
  shiftMinutes,
  shiftsInWeek,
  shiftsOnDay,
  shiftsOverlap,
  shiftWeekStart,
} from "@/lib/domain/shifts";
import { zonedTimeToUtc } from "@/lib/time/zoned";

const NEW_YORK = "America/New_York";
const MONDAY_WEEK = { timeZone: NEW_YORK, weekStartsOn: 1 };
const SUNDAY_WEEK = { timeZone: NEW_YORK, weekStartsOn: 0 };

/** A New York shift. `endDay` is only needed for a shift past midnight. */
function shift(
  day: string,
  from: string,
  to: string,
  { id = "shift", breakMinutes = 0, endDay = day } = {},
): ScheduleShift {
  return {
    id,
    employeeId: "priya",
    startsAt: zonedTimeToUtc(day, from, NEW_YORK),
    endsAt: zonedTimeToUtc(endDay, to, NEW_YORK),
    breakMinutes,
  };
}

const ids = (shifts: { id: string }[]) => shifts.map(({ id }) => id);

describe("shiftMinutes", () => {
  test("counts from start to end, past midnight too", () => {
    expect(shiftMinutes(shift("2026-12-26", "10:00", "18:15"))).toBe(495);
    const late = shift("2026-12-26", "22:00", "02:00", {
      endDay: "2026-12-27",
    });
    expect(shiftMinutes(late)).toBe(240);
  });

  test.each(["2027-03-14", "2027-11-07"])(
    "10 AM to 6 PM is 8 hours on %s, when the clocks change",
    (day) => {
      expect(shiftMinutes(shift(day, "10:00", "18:00"))).toBe(480);
    },
  );

  test("counts the hours really worked when the clocks change mid-shift", () => {
    // 10 PM to 6 AM looks like 8 hours on the clock both times.
    const spring = shift("2027-03-13", "22:00", "06:00", {
      endDay: "2027-03-14",
    });
    const fall = shift("2027-11-06", "22:00", "06:00", {
      endDay: "2027-11-07",
    });
    expect(shiftMinutes(spring)).toBe(7 * 60);
    expect(shiftMinutes(fall)).toBe(9 * 60);
  });
});

describe("paidMinutes", () => {
  test("takes the break off", () => {
    const withBreak = { breakMinutes: 30 };
    expect(paidMinutes(shift("2026-12-26", "10:00", "18:00", withBreak))).toBe(
      450,
    );
    expect(paidMinutes(shift("2026-12-26", "12:00", "16:00"))).toBe(240);
  });

  test("is never below 0", () => {
    const withBreak = { breakMinutes: 90 };
    expect(paidMinutes(shift("2026-12-26", "10:00", "11:00", withBreak))).toBe(
      0,
    );
  });
});

test.each([
  [240, 0],
  [359, 0],
  [360, 30],
  [480, 30],
])("a shift of %i minutes gets a %i minute break", (minutes, expected) => {
  expect(defaultBreakMinutes(minutes)).toBe(expected);
});

describe("shiftsOverlap", () => {
  const day = "2026-12-26";
  const morning = shift(day, "09:00", "14:00");

  test.each([
    ["shares its last minutes", "13:45", "18:00", true],
    ["shares its first minutes", "07:00", "09:15", true],
    ["is inside it", "10:00", "11:00", true],
    ["is around it", "08:00", "15:00", true],
    ["is the same", "09:00", "14:00", true],
    ["starts when it ends", "14:00", "18:00", false],
    ["ends when it starts", "07:00", "09:00", false],
    ["is later that day", "16:00", "18:00", false],
    ["has no length", "10:00", "10:00", false],
  ])("a shift that %s", (_, from, to, expected) => {
    const other = shift(day, from, to);
    expect(shiftsOverlap(morning, other)).toBe(expected);
    expect(shiftsOverlap(other, morning)).toBe(expected);
  });
});

describe("the day and week a shift belongs to", () => {
  // Sunday evening in New York is already Monday in UTC.
  const sundayNight = shift("2026-12-27", "22:00", "02:00", {
    endDay: "2026-12-28",
  });

  test("the day is the one it starts on, in the store's time zone", () => {
    expect(shiftDay(sundayNight, NEW_YORK)).toBe("2026-12-27");
    expect(shiftDay(sundayNight, "UTC")).toBe("2026-12-28");
  });

  test("the week follows the store's first day of the week", () => {
    expect(shiftWeekStart(sundayNight, MONDAY_WEEK)).toBe("2026-12-21");
    expect(shiftWeekStart(sundayNight, SUNDAY_WEEK)).toBe("2026-12-27");
  });
});

describe("shiftsOnDay and shiftsInWeek", () => {
  const shifts = [
    shift("2026-12-20", "22:00", "02:00", {
      id: "sunday before",
      endDay: "2026-12-21",
    }),
    shift("2026-12-21", "00:00", "06:00", { id: "monday, first minute" }),
    shift("2026-12-26", "10:00", "18:00", { id: "saturday" }),
    shift("2026-12-27", "23:45", "03:00", {
      id: "sunday, last quarter hour",
      endDay: "2026-12-28",
    }),
    shift("2026-12-28", "00:00", "06:00", { id: "monday after" }),
  ];

  test("a day holds the shifts that start on it, not those that end on it", () => {
    expect(ids(shiftsOnDay(shifts, "2026-12-21", NEW_YORK))).toEqual([
      "monday, first minute",
    ]);
    expect(ids(shiftsOnDay(shifts, "2026-12-27", NEW_YORK))).toEqual([
      "sunday, last quarter hour",
    ]);
    expect(shiftsOnDay(shifts, "2026-12-24", NEW_YORK)).toEqual([]);
  });

  test("a week holds the shifts that start in it", () => {
    expect(ids(shiftsInWeek(shifts, "2026-12-21", MONDAY_WEEK))).toEqual([
      "monday, first minute",
      "saturday",
      "sunday, last quarter hour",
    ]);
  });

  test.each([
    ["2027-03-08", "2027-03-14", "2027-03-15"],
    ["2027-11-01", "2027-11-07", "2027-11-08"],
  ])(
    "the week of %s, when the clocks change, ends at local midnight",
    (weekStart, lastDay, nextDay) => {
      const aroundMidnight = [
        shift(lastDay, "23:45", "23:59", { id: "in" }),
        shift(nextDay, "00:00", "01:00", { id: "out" }),
      ];
      expect(ids(shiftsInWeek(aroundMidnight, weekStart, MONDAY_WEEK))).toEqual(
        ["in"],
      );
      expect(ids(shiftsOnDay(aroundMidnight, lastDay, NEW_YORK))).toEqual([
        "in",
      ]);
    },
  );
});
