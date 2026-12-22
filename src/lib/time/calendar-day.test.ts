import { describe, expect, test } from "vitest";
import { addDays, daysBetween, todayInTimeZone } from "./calendar-day";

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
