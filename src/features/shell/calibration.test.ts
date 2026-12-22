import { describe, expect, test } from "vitest";
import { calibrationPercent, isCalibrating } from "./calibration";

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
