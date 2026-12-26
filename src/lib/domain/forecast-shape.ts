/**
 * How busy the hours of one day are next to each other, for the tiny bar chart
 * in the schedule's forecast row.
 */
import type { CoverageHour } from "./coverage.ts";

export type ForecastBar = {
  start: Date;
  /**
   * The height, from 0 to 1, where 1 is the day's busiest hour. `null` means
   * there is no forecast for the hour, which is not the same as no sales.
   */
  share: number | null;
};

export type ForecastShape = {
  /** One for every hour the store is open, in order. */
  bars: ForecastBar[];
  /** The earliest one wins a tie. `null` when no sales are expected at all. */
  busiest: {
    start: Date;
    /** How many sales, to the nearest whole one. */
    expectedSales: number;
  } | null;
};

/** Give the hours of one day, in order. */
export function forecastShape(hours: readonly CoverageHour[]): ForecastShape {
  let busiest: { start: Date; expected: number } | null = null;
  for (const { start, expectedTransactions } of hours) {
    const expected = expectedTransactions ?? 0;
    if (expected > (busiest?.expected ?? 0)) busiest = { start, expected };
  }

  return {
    bars: hours.map(({ start, expectedTransactions }) => ({
      start,
      share:
        expectedTransactions === null
          ? null
          : busiest === null
            ? 0
            : expectedTransactions / busiest.expected,
    })),
    busiest: busiest && {
      start: busiest.start,
      expectedSales: Math.round(busiest.expected),
    },
  };
}
