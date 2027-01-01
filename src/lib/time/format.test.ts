import { afterEach, describe, expect, test, vi } from "vitest";
import {
  formatDayLong,
  formatDayMedium,
  formatDayRange,
  formatDayShort,
  formatDuration,
  formatHourLabel,
  formatHours,
  formatHourSpan,
  formatMonthDay,
  formatTime,
  formatTimeOfDay,
  formatTimeRange,
  formatTimeRangeWords,
  formatWeekday,
  formatWeekdayShort,
  formatWeekRange,
  formatWeekRangeLong,
} from "./format";
import { zonedTimeToUtc } from "./zoned";

// The expected UTC times are worked out by hand. New York is UTC-5 in winter
// and UTC-4 in summer, Los Angeles is UTC-8 in winter, and Newfoundland
// (St. John's) is UTC-3:30 in winter.
const NEW_YORK = "America/New_York";
const LOS_ANGELES = "America/Los_Angeles";
const NEWFOUNDLAND = "America/St_Johns";

const utc = (text: string) => new Date(text);
const newYork = (time: string, day = "2026-12-26") =>
  zonedTimeToUtc(day, time, NEW_YORK);

const NOT_DAYS = ["2027-02-30", "2027-1-5", "yesterday", ""];

describe("formatTime", () => {
  test("shows minutes only when they are not zero", () => {
    expect(formatTime(utc("2026-12-26T15:00:00Z"), NEW_YORK)).toBe("10 AM");
    expect(formatTime(utc("2026-12-26T14:30:00Z"), NEW_YORK)).toBe("9:30 AM");
    expect(formatTime(utc("2026-12-26T14:05:00Z"), NEW_YORK)).toBe("9:05 AM");
  });

  test("noon is 12 PM and midnight is 12 AM", () => {
    expect(formatTime(utc("2026-12-26T17:00:00Z"), NEW_YORK)).toBe("12 PM");
    expect(formatTime(utc("2026-12-26T05:00:00Z"), NEW_YORK)).toBe("12 AM");
    expect(formatTime(utc("2026-12-26T05:15:00Z"), NEW_YORK)).toBe("12:15 AM");
  });

  test("the same instant reads differently in each store's zone", () => {
    const instant = utc("2026-12-26T18:00:00Z");
    expect(formatTime(instant, NEW_YORK)).toBe("1 PM");
    expect(formatTime(instant, LOS_ANGELES)).toBe("10 AM");
    expect(formatTime(instant, NEWFOUNDLAND)).toBe("2:30 PM");
  });

  test("both 1:30 AMs on the day the clocks go back", () => {
    expect(formatTime(utc("2027-11-07T05:30:00Z"), NEW_YORK)).toBe("1:30 AM");
    expect(formatTime(utc("2027-11-07T06:30:00Z"), NEW_YORK)).toBe("1:30 AM");
  });

  test("puts a plain space before AM and PM", () => {
    // Some versions of Node print a special narrow space there. It looks the
    // same but does not match a typed space.
    expect(formatTime(newYork("09:30"), NEW_YORK)).toMatch(/^[\x20-\x7e]+$/);
  });

  test("refuses a broken date or an unknown zone", () => {
    expect(() => formatTime(utc("nonsense"), NEW_YORK)).toThrow();
    expect(() => formatTime(newYork("10:00"), "Mars/Olympus")).toThrow();
    expect(() => formatTime(newYork("10:00"), "")).toThrow();
  });
});

describe("formatTimeOfDay", () => {
  test.each([
    ["16:15", "4:15 PM"],
    ["10:00", "10 AM"],
    ["10:00:00", "10 AM"],
    ["12:00", "12 PM"],
    ["00:00", "12 AM"],
    ["24:00", "12 AM"],
    ["23:59", "11:59 PM"],
  ])("%s is %s", (time, expected) => {
    expect(formatTimeOfDay(time)).toBe(expected);
  });

  test("refuses something that is not a time", () => {
    expect(() => formatTimeOfDay("25:00")).toThrow(/Not a time of day/);
    expect(() => formatTimeOfDay("4 PM")).toThrow(/Not a time of day/);
  });
});

describe("formatTimeRange", () => {
  test.each([
    // Both ends in the same half of the day: AM or PM is said once.
    ["12:00", "16:00", "12 – 4 PM"],
    ["10:00", "11:30", "10 – 11:30 AM"],
    ["00:00", "04:00", "12 – 4 AM"],
    // Noon belongs to the afternoon, so a morning that ends at noon needs both.
    ["10:00", "12:00", "10 AM – 12 PM"],
    ["10:00", "18:00", "10 AM – 6 PM"],
    ["09:30", "13:00", "9:30 AM – 1 PM"],
    // Midnight at the end of the day is 12 AM.
    ["16:00", "24:00", "4 PM – 12 AM"],
  ])("%s to %s is %s", (start, end, expected) => {
    expect(formatTimeRange(newYork(start), newYork(end), NEW_YORK)).toBe(
      expected,
    );
  });

  test("a shift that ends after midnight", () => {
    const start = newYork("20:00");
    const end = newYork("02:00", "2026-12-27");
    expect(formatTimeRange(start, end, NEW_YORK)).toBe("8 PM – 2 AM");
  });

  test("ends on different days always say AM or PM twice", () => {
    // "10 – 11 AM" would look like one hour, not twenty-five.
    const end = newYork("11:00", "2026-12-27");
    expect(formatTimeRange(newYork("10:00"), end, NEW_YORK)).toBe(
      "10 AM – 11 AM",
    );
  });

  test.each([NEW_YORK, LOS_ANGELES, NEWFOUNDLAND])(
    "a 10 to 6 shift reads the same on the days the clocks change in %s",
    (timeZone) => {
      for (const day of ["2027-03-14", "2027-11-07"]) {
        const start = zonedTimeToUtc(day, "10:00", timeZone);
        const end = zonedTimeToUtc(day, "18:00", timeZone);
        expect(formatTimeRange(start, end, timeZone)).toBe("10 AM – 6 PM");
      }
    },
  );

  test("a shift over the hour the clocks change", () => {
    // 1 AM to 3 AM on March 14 is one real hour. The clock times still show.
    const start = utc("2027-03-14T06:00:00Z");
    const end = utc("2027-03-14T07:00:00Z");
    expect(formatTimeRange(start, end, NEW_YORK)).toBe("1 – 3 AM");
  });

  test("refuses a broken date at either end", () => {
    const broken = utc("nonsense");
    const fine = newYork("10:00");
    expect(() => formatTimeRange(broken, fine, NEW_YORK)).toThrow();
    expect(() => formatTimeRange(fine, broken, NEW_YORK)).toThrow();
  });
});

describe("formatTimeRangeWords", () => {
  test.each([
    ["12:00", "16:00", "12 to 4 PM"],
    ["10:00", "18:00", "10 AM to 6 PM"],
    ["09:30", "11:15", "9:30 to 11:15 AM"],
  ])("%s to %s is %s", (start, end, expected) => {
    expect(formatTimeRangeWords(newYork(start), newYork(end), NEW_YORK)).toBe(
      expected,
    );
  });

  test("uses the store's zone", () => {
    const start = utc("2026-12-26T18:00:00Z");
    const end = utc("2026-12-26T20:00:00Z");
    expect(formatTimeRangeWords(start, end, LOS_ANGELES)).toBe(
      "10 AM to 12 PM",
    );
  });
});

describe("formatHourSpan", () => {
  test.each([
    ["12:00", "16:00", "12–4"],
    ["10:00", "12:00", "10–12"],
    ["09:30", "11:00", "9:30–11"],
    ["20:00", "24:00", "8–12"],
  ])("%s to %s is %s", (start, end, expected) => {
    expect(formatHourSpan(newYork(start), newYork(end), NEW_YORK)).toBe(
      expected,
    );
  });

  test("uses the store's zone", () => {
    const start = utc("2026-12-26T18:00:00Z");
    const end = utc("2026-12-26T20:00:00Z");
    expect(formatHourSpan(start, end, LOS_ANGELES)).toBe("10–12");
    expect(formatHourSpan(start, end, NEWFOUNDLAND)).toBe("2:30–4:30");
  });
});

describe("formatHourLabel", () => {
  test.each([
    ["10:00", "10am"],
    ["12:00", "12pm"],
    ["16:00", "4pm"],
    ["00:00", "12am"],
    ["09:30", "9:30am"],
  ])("%s is %s", (time, expected) => {
    expect(formatHourLabel(newYork(time), NEW_YORK)).toBe(expected);
  });

  test("uses the store's zone", () => {
    const instant = utc("2026-12-26T18:00:00Z");
    expect(formatHourLabel(instant, LOS_ANGELES)).toBe("10am");
  });
});

describe("days", () => {
  test("each form of the same day", () => {
    expect(formatDayShort("2026-12-21")).toBe("Mon 21");
    expect(formatDayMedium("2026-12-26")).toBe("Sat, Dec 26");
    expect(formatDayLong("2026-12-26")).toBe("Saturday, December 26");
    expect(formatWeekday("2026-12-26")).toBe("Saturday");
    expect(formatWeekdayShort("2026-12-26")).toBe("Sat");
  });

  test("a day of the month below 10 has no leading zero", () => {
    expect(formatDayShort("2027-01-03")).toBe("Sun 3");
    expect(formatDayMedium("2027-01-03")).toBe("Sun, Jan 3");
    expect(formatMonthDay("2027-01-03")).toBe("Jan 3");
    expect(formatDayLong("2027-01-03")).toBe("Sunday, January 3");
  });

  test("the days the clocks change are both Sundays", () => {
    expect(formatDayMedium("2027-03-14")).toBe("Sun, Mar 14");
    expect(formatDayMedium("2027-11-07")).toBe("Sun, Nov 7");
  });

  test("a leap day", () => {
    expect(formatDayMedium("2028-02-29")).toBe("Tue, Feb 29");
  });

  test.each([
    formatDayShort,
    formatDayMedium,
    formatMonthDay,
    formatDayLong,
    formatWeekday,
    formatWeekdayShort,
    formatWeekRange,
    formatWeekRangeLong,
  ])("$name refuses something that is not a day", (format) => {
    for (const day of NOT_DAYS) {
      expect(() => format(day)).toThrow(/Not a calendar day/);
    }
  });
});

describe("week ranges", () => {
  test.each([
    ["2026-12-21", "Dec 21 – 27", "Dec 21 – 27, 2026"],
    // Across a month end in one year, the year is said once.
    ["2026-09-28", "Sep 28 – Oct 4", "Sep 28 – Oct 4, 2026"],
    ["2026-12-28", "Dec 28 – Jan 3", "Dec 28, 2026 – Jan 3, 2027"],
    // The weeks holding the two clock changes, for a store starting on Sunday.
    ["2027-03-14", "Mar 14 – 20", "Mar 14 – 20, 2027"],
    ["2027-11-07", "Nov 7 – 13", "Nov 7 – 13, 2027"],
  ])("the week from %s", (weekStart, short, long) => {
    expect(formatWeekRange(weekStart)).toBe(short);
    expect(formatWeekRangeLong(weekStart)).toBe(long);
  });
});

describe("formatHours", () => {
  test.each([
    [8790, "146.5"],
    [480, "8"],
    [465, "7.75"],
    [240, "4"],
    [0, "0"],
    [440, "7.33"],
    [75_000, "1,250"],
    [-30, "-0.5"],
    [-0, "0"],
  ])("%d minutes is %s", (minutes, expected) => {
    expect(formatHours(minutes)).toBe(expected);
  });

  test.each([7.5, Number.NaN, Number.POSITIVE_INFINITY])(
    "refuses %d",
    (minutes) => {
      expect(() => formatHours(minutes)).toThrow(/Not a whole number/);
    },
  );
});

describe("formatDuration", () => {
  test.each([
    [0, "0 min"],
    [15, "15 min"],
    [60, "1 h"],
    [75, "1 h 15 min"],
    [240, "4 h"],
  ])("%d minutes is %s", (minutes, expected) => {
    expect(formatDuration(minutes)).toBe(expected);
  });

  test.each([7.5, -15, Number.NaN])("refuses %d", (minutes) => {
    expect(() => formatDuration(minutes)).toThrow(/Not a length of time/);
  });
});

describe("the time zone of the machine", () => {
  afterEach(() => {
    vi.unstubAllEnvs();
    vi.resetModules();
  });

  // Each run pretends the computer is somewhere else, then loads the file again
  // so that nothing it built and kept in an earlier run is reused.
  test.each([
    ["Asia/Kolkata", -330],
    ["America/Los_Angeles", 480],
    ["Pacific/Kiritimati", -840],
  ])("changes nothing when it is %s", async (machineZone, offset) => {
    vi.stubEnv("TZ", machineZone);
    vi.resetModules();
    // Proof that the pretending worked: the machine's own clock has moved.
    expect(new Date(2026, 11, 26).getTimezoneOffset()).toBe(offset);

    const fresh = await import("./format");
    const start = utc("2026-12-26T17:00:00Z");
    const end = utc("2026-12-26T21:00:00Z");
    expect(fresh.formatTime(start, NEW_YORK)).toBe("12 PM");
    expect(fresh.formatTimeRange(start, end, NEW_YORK)).toBe("12 – 4 PM");
    expect(fresh.formatHourSpan(start, end, NEW_YORK)).toBe("12–4");
    expect(fresh.formatHourLabel(start, NEW_YORK)).toBe("12pm");
    expect(fresh.formatDayShort("2026-12-21")).toBe("Mon 21");
    expect(fresh.formatDayMedium("2026-12-26")).toBe("Sat, Dec 26");
    expect(fresh.formatDayLong("2026-12-26")).toBe("Saturday, December 26");
    expect(fresh.formatWeekRangeLong("2026-12-28")).toBe(
      "Dec 28, 2026 – Jan 3, 2027",
    );
  });
});

describe("formatDayRange", () => {
  test.each([
    ["2026-12-31", "2026-12-31", "Thu, Dec 31, 2026"],
    ["2026-12-28", "2026-12-31", "Dec 28 – 31, 2026"],
    ["2026-11-30", "2026-12-01", "Nov 30 – Dec 1, 2026"],
    ["2026-12-31", "2027-01-01", "Dec 31, 2026 – Jan 1, 2027"],
    // The same month and day, a year apart.
    ["2026-12-31", "2027-12-31", "Dec 31, 2026 – Dec 31, 2027"],
  ])("%s to %s is %s", (first, last, expected) => {
    expect(formatDayRange(first, last)).toBe(expected);
  });

  test("refuses a day that does not exist", () => {
    expect(() => formatDayRange("2027-02-30", "2027-03-01")).toThrow();
  });
});
