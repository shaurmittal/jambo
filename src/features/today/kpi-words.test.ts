import { describe, expect, test } from "vitest";
import {
  cashAsOf,
  cashSummary,
  recordedNote,
  salesChange,
  seriesSummary,
} from "./kpi-words";

const comparedWith = { from: "2026-12-15", to: "2026-12-15" };
const change = (
  changePct: number | null,
  period: "today" | "week" | "month" = "today",
) => salesChange({ salesCents: 1, changePct }, { period, comparedWith });

describe("the sales chip", () => {
  test.each([
    [8, { text: "+8% vs last Tue", direction: "up" }],
    [-3, { text: "-3% vs last Tue", direction: "down" }],
    [0, { text: "0% vs last Tue", direction: "flat" }],
    [null, { text: "No comparison yet", direction: "flat" }],
  ])("%s", (pct, expected) => {
    expect(change(pct)).toEqual(expected);
  });

  test("says what a longer period is compared with", () => {
    expect(change(4, "week").text).toBe("+4% vs prior 7 days");
    expect(change(4, "month").text).toBe("+4% vs prior 30 days");
  });
});

describe("what a small chart shows, in words", () => {
  test("a series names its highest day", () => {
    const series = [
      { day: "2026-12-20", cents: 400_000 },
      { day: "2026-12-21", cents: null },
      { day: "2026-12-22", cents: 482_000 },
    ];
    expect(seriesSummary("Sales", series, "USD")).toBe(
      "Sales over the last 3 days, highest on Tue, Dec 22 at $4,820.",
    );
  });

  test("a series of zeros", () => {
    const series = [{ day: "2026-12-20", cents: 0 }];
    expect(seriesSummary("Missed demand", series, "USD")).toBe(
      "Missed demand over the last 1 days, no amount on any of them.",
    );
  });

  test("cash says where it starts and ends", () => {
    const points = [
      { day: "2026-12-23", balanceCents: 2_310_000 },
      { day: "2027-01-06", balanceCents: 1_840_000 },
    ];
    expect(cashSummary(points, "USD")).toBe(
      "Expected cash, from $23.1k on Wed, Dec 23 to $18.4k on Wed, Jan 6.",
    );
  });
});

describe("when days are missing", () => {
  test.each([
    ["week", 6, "6 of 7 days recorded"],
    ["month", 14, "14 of 30 days recorded"],
    ["week", 7, null],
    ["month", 30, null],
    // Then there is no number either, and the card says so.
    ["week", 0, null],
    ["today", 0, null],
    ["today", 1, null],
  ] as const)("%s with %i days", (period, daysRecorded, expected) => {
    expect(recordedNote({ period, daysRecorded })).toBe(expected);
  });
});

describe("the day the cash was worked out", () => {
  // Every period ends yesterday, so today is Jan 5.
  const range = { from: "2026-12-29", to: "2027-01-04" };
  test.each([
    ["2027-01-05", null],
    ["2027-01-04", "As of Jan 4"],
    ["2027-01-01", "As of Jan 1"],
  ])("%s", (asOfDay, expected) => {
    expect(cashAsOf({ asOfDay }, range)).toBe(expected);
  });
});
