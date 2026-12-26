import { describe, expect, test } from "vitest";
import {
  addDays,
  assertCalendarDay,
  daysBetween,
  isCalendarDay,
  startOfWeek,
  todayInTimeZone,
  weekDays,
  weekdayOf,
} from "./calendar-day";

describe("todayInTimeZone", () => {
  test("uses the store's time zone, not UTC", () => {
    // 03:30 UTC on Dec 23 is still the evening of Dec 22 in Columbus, Ohio.
    const now = new Date("2026-12-23T03:30:00Z");
    expect(todayInTimeZone("America/New_York", now)).toBe("2026-12-22");
    expect(todayInTimeZone("UTC", now)).toBe("2026-12-23");
    expect(todayInTimeZone("Asia/Tokyo", now)).toBe("2026-12-23");
  });

  test("pads the month and day", () => {
    const now = new Date("2027-03-05T15:00:00Z");
    expect(todayInTimeZone("America/New_York", now)).toBe("2027-03-05");
  });
});

describe("daysBetween", () => {
  test("counts whole days", () => {
    expect(daysBetween("2026-12-18", "2026-12-22")).toBe(4);
    expect(daysBetween("2026-12-22", "2026-12-22")).toBe(0);
    expect(daysBetween("2026-12-22", "2026-12-18")).toBe(-4);
  });

  test("crosses months, years and daylight-saving changes", () => {
    expect(daysBetween("2026-12-30", "2027-01-02")).toBe(3);
    expect(daysBetween("2027-03-13", "2027-03-15")).toBe(2);
    expect(daysBetween("2027-11-06", "2027-11-08")).toBe(2);
  });

  test("refuses something that is not a day", () => {
    expect(() => daysBetween("yesterday", "2026-12-22")).toThrow();
  });
});

describe("addDays", () => {
  test("moves forward and back", () => {
    expect(addDays("2026-12-22", -4)).toBe("2026-12-18");
    expect(addDays("2026-12-30", 3)).toBe("2027-01-02");
    expect(addDays("2027-03-13", 2)).toBe("2027-03-15");
  });
});

describe("assertCalendarDay", () => {
  test("accepts real days, including a leap day", () => {
    expect(() => assertCalendarDay("2026-12-26")).not.toThrow();
    expect(() => assertCalendarDay("2028-02-29")).not.toThrow();
  });

  test.each([
    "2027-02-29",
    "2027-02-30",
    "2027-13-01",
    "2027-00-10",
    "2027-1-5",
    "2027-01-05T00:00:00Z",
    "yesterday",
    "",
  ])("refuses %j", (day) => {
    expect(() => assertCalendarDay(day)).toThrow(/Not a calendar day/);
  });
});

describe("isCalendarDay", () => {
  test.each(["2026-12-26", "2028-02-29", "2027-01-01", "2026-12-31"])(
    "%j is a day",
    (text) => {
      expect(isCalendarDay(text)).toBe(true);
    },
  );

  test.each([
    "2027-02-29",
    "2027-02-30",
    "2027-13-01",
    "2027-00-10",
    "2026-1-5",
    "26-12-26",
    "2026-12-26T10:00",
    "2026-12-26-01",
    " 2026-12-26",
    "2026-12-26\n",
    "+002026-12-26",
    "-2026-12-26",
    "today",
    "",
  ])("%j is not a day, and does not throw", (text) => {
    expect(isCalendarDay(text)).toBe(false);
  });
});

describe("weekdayOf", () => {
  test("numbers the days from Sunday (0) to Saturday (6)", () => {
    expect(weekdayOf("2026-12-20")).toBe(0);
    expect(weekdayOf("2026-12-21")).toBe(1);
    expect(weekdayOf("2026-12-22")).toBe(2);
    expect(weekdayOf("2026-12-26")).toBe(6);
  });

  test("is right on the daylight-saving days, which are Sundays", () => {
    expect(weekdayOf("2027-03-14")).toBe(0);
    expect(weekdayOf("2027-11-07")).toBe(0);
  });

  test("refuses something that is not a day", () => {
    expect(() => weekdayOf("2027-02-30")).toThrow(/Not a calendar day/);
    expect(() => weekdayOf("yesterday")).toThrow(/Not a calendar day/);
  });
});

describe("startOfWeek", () => {
  test("finds the Monday of a week that starts on Monday", () => {
    expect(startOfWeek("2026-12-22", 1)).toBe("2026-12-21");
    expect(startOfWeek("2026-12-27", 1)).toBe("2026-12-21");
  });

  test("the first day of the week returns itself", () => {
    expect(startOfWeek("2026-12-21", 1)).toBe("2026-12-21");
    expect(startOfWeek("2026-12-20", 0)).toBe("2026-12-20");
  });

  // January 1, 2027 is a Friday.
  test.each([
    [0, "2026-12-27"],
    [1, "2026-12-28"],
    [2, "2026-12-29"],
    [3, "2026-12-30"],
    [4, "2026-12-31"],
    [5, "2027-01-01"],
    [6, "2026-12-26"],
  ])("across a new year, weeks starting on %i", (weekStartsOn, expected) => {
    expect(startOfWeek("2027-01-01", weekStartsOn)).toBe(expected);
  });

  // March 2, 2027 is a Tuesday.
  test.each([
    [0, "2027-02-28"],
    [1, "2027-03-01"],
    [2, "2027-03-02"],
    [3, "2027-02-24"],
    [4, "2027-02-25"],
    [5, "2027-02-26"],
    [6, "2027-02-27"],
  ])("across a month end, weeks starting on %i", (weekStartsOn, expected) => {
    expect(startOfWeek("2027-03-02", weekStartsOn)).toBe(expected);
  });

  test("refuses a bad day or a weekday outside 0 to 6", () => {
    expect(() => startOfWeek("2027-02-30", 1)).toThrow(/Not a calendar day/);
    expect(() => startOfWeek("2026-12-22", 7)).toThrow(/Not a weekday/);
    expect(() => startOfWeek("2026-12-22", -1)).toThrow(/Not a weekday/);
    expect(() => startOfWeek("2026-12-22", 1.5)).toThrow(/Not a weekday/);
  });
});

describe("weekDays", () => {
  test("lists seven days in a row across a new year", () => {
    expect(weekDays("2026-12-28")).toEqual([
      "2026-12-28",
      "2026-12-29",
      "2026-12-30",
      "2026-12-31",
      "2027-01-01",
      "2027-01-02",
      "2027-01-03",
    ]);
  });

  test("does not skip or repeat a day when the clocks change", () => {
    expect(weekDays("2027-03-11")).toEqual([
      "2027-03-11",
      "2027-03-12",
      "2027-03-13",
      "2027-03-14",
      "2027-03-15",
      "2027-03-16",
      "2027-03-17",
    ]);
    expect(weekDays("2027-11-04")).toEqual([
      "2027-11-04",
      "2027-11-05",
      "2027-11-06",
      "2027-11-07",
      "2027-11-08",
      "2027-11-09",
      "2027-11-10",
    ]);
  });

  test("refuses something that is not a day", () => {
    expect(() => weekDays("2027-02-30")).toThrow(/Not a calendar day/);
  });
});
