import { describe, expect, test } from "vitest";
import { MAX_TIME_OFF_DAYS, timeOffDays, timeOffProblem } from "./time-off";

const TODAY = "2026-12-26";
const range = (startsOn: string, endsOn: string) => ({ startsOn, endsOn });

test("the first and the last day both count", () => {
  expect(timeOffDays(range("2026-12-31", "2026-12-31"))).toBe(1);
  expect(timeOffDays(range("2026-12-31", "2027-01-01"))).toBe(2);
});

describe("timeOffProblem", () => {
  test.each([
    ["one day", range("2026-12-31", "2026-12-31")],
    ["today", range(TODAY, TODAY)],
    ["one that has begun and goes on", range("2026-12-20", TODAY)],
    ["the longest there is", range("2027-01-01", "2028-12-30")],
  ])("%s is fine", (_name, days) => {
    expect(timeOffProblem(days, TODAY)).toBeNull();
  });

  test("the longest there is, is two years", () => {
    expect(timeOffDays(range("2027-01-01", "2028-12-30"))).toBe(
      MAX_TIME_OFF_DAYS,
    );
    expect(timeOffProblem(range("2027-01-01", "2028-12-31"), TODAY)).toBe(
      "too_long",
    );
  });

  test("an end before the start, also when both are over", () => {
    expect(timeOffProblem(range("2027-01-02", "2027-01-01"), TODAY)).toBe(
      "ends_before_start",
    );
    expect(timeOffProblem(range("2026-01-02", "2026-01-01"), TODAY)).toBe(
      "ends_before_start",
    );
  });

  test("one that is already over", () => {
    expect(timeOffProblem(range("2026-12-20", "2026-12-25"), TODAY)).toBe(
      "over",
    );
  });
});
