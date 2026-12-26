import { describe, expect, test } from "vitest";
import type { CoverageHour } from "@/lib/domain/coverage";
import { forecastShape } from "@/lib/domain/forecast-shape";

/** Back-to-back open hours from 15:00 UTC with these expected sales. */
const hoursWith = (...expected: (number | null)[]): CoverageHour[] =>
  expected.map((expectedTransactions, index) => ({
    start: new Date(Date.UTC(2026, 11, 26, 15 + index)),
    end: new Date(Date.UTC(2026, 11, 26, 16 + index)),
    time: `${10 + index}:00`,
    endTime: `${11 + index}:00`,
    expectedTransactions,
    needed: 1,
    scheduled: 1,
    short: 0,
  }));

describe("forecastShape", () => {
  test("measures every hour against the busiest one", () => {
    const hours = hoursWith(5, 20, 10);
    expect(forecastShape(hours)).toEqual({
      bars: [
        { start: hours[0].start, share: 0.25 },
        { start: hours[1].start, share: 1 },
        { start: hours[2].start, share: 0.5 },
      ],
      busiest: { start: hours[1].start, expectedSales: 20 },
    });
  });

  test("takes the earliest of two equally busy hours", () => {
    const hours = hoursWith(6, 14, 14);
    expect(forecastShape(hours).busiest?.start).toEqual(hours[1].start);
  });

  test("rounds the busiest hour to whole sales", () => {
    expect(forecastShape(hoursWith(13.6)).busiest?.expectedSales).toBe(14);
  });

  test("an hour without a forecast has no height, which is not zero", () => {
    const { bars } = forecastShape(hoursWith(0, null, 8));
    expect(bars.map(({ share }) => share)).toEqual([0, null, 1]);
  });

  test.each([
    ["no hour has a forecast", hoursWith(null, null)],
    ["nothing is expected all day", hoursWith(0, 0)],
    ["the store is closed", []],
  ])("has no busiest hour when %s", (_, hours) => {
    expect(forecastShape(hours).busiest).toBeNull();
  });

  test("a day of zeros does not divide by zero", () => {
    const { bars } = forecastShape(hoursWith(0, 0));
    expect(bars.map(({ share }) => share)).toEqual([0, 0]);
  });
});
