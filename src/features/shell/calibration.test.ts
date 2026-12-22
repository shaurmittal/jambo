import { describe, expect, test } from "vitest";
import {
  calibrationFor,
  calibrationPercent,
  isCalibrating,
} from "./calibration";

describe("calibrationFor", () => {
  const chicago = "America/Chicago";
  // 6 PM on December 22 in Chicago.
  const now = new Date("2026-12-23T00:00:00Z");

  test.each([
    { startedOn: "2026-12-22", day: 1 },
    { startedOn: "2026-12-18", day: 5 },
    { startedOn: "2026-12-16", day: 7 },
    { startedOn: "2026-12-15", day: 8 },
  ])("started on $startedOn: day $day", ({ startedOn, day }) => {
    expect(calibrationFor({ startedOn, timeZone: chicago, now })).toEqual({
      day,
      totalDays: 7,
    });
  });

  test("goes by the calendar in the store's time zone", () => {
    const startedOn = "2026-12-18";
    // The same moment is already December 23 in London and Auckland.
    expect(
      calibrationFor({ startedOn, timeZone: "Europe/London", now })?.day,
    ).toBe(6);
    expect(
      calibrationFor({ startedOn, timeZone: "Pacific/Auckland", now })?.day,
    ).toBe(6);
  });

  test("the day changes at the store's midnight", () => {
    const at = (time: string) =>
      calibrationFor({
        startedOn: "2026-12-22",
        timeZone: chicago,
        now: new Date(time),
      })?.day;
    expect(at("2026-12-23T05:59:59Z")).toBe(1);
    expect(at("2026-12-23T06:00:00Z")).toBe(2);
  });

  test("is null before it starts, or when it has no start date", () => {
    expect(
      calibrationFor({ startedOn: "2026-12-23", timeZone: chicago, now }),
    ).toBeNull();
    expect(
      calibrationFor({ startedOn: null, timeZone: chicago, now }),
    ).toBeNull();
  });
});

describe("isCalibrating", () => {
  test("is true up to and including the last day", () => {
    expect(isCalibrating({ day: 5, totalDays: 7 })).toBe(true);
    expect(isCalibrating({ day: 7, totalDays: 7 })).toBe(true);
  });

  test("is false once the last day has passed", () => {
    expect(isCalibrating({ day: 8, totalDays: 7 })).toBe(false);
  });
});

describe("calibrationPercent", () => {
  test("is the share of days reached", () => {
    expect(calibrationPercent({ day: 5, totalDays: 7 })).toBeCloseTo(71.43, 2);
    expect(calibrationPercent({ day: 7, totalDays: 7 })).toBe(100);
  });

  test("never leaves the 0 to 100 range", () => {
    expect(calibrationPercent({ day: -1, totalDays: 7 })).toBe(0);
    expect(calibrationPercent({ day: 9, totalDays: 7 })).toBe(100);
  });
});
