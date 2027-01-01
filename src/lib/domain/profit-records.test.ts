import { describe, expect, test } from "vitest";
import { addDays } from "@/lib/time/calendar-day";
import { incompleteWords, stoppedOn } from "./profit-records";

const YESTERDAY = "2027-01-04";
const ago = (...days: number[]) => days.map((n) => addDays(YESTERDAY, -n));

describe("when a record should have been there by now", () => {
  test.each([
    ["every day, up to yesterday", ago(3, 2, 1, 0), null],
    ["every day, and then four days of nothing", ago(6, 5, 4), ago(4)[0]],
    ["once a month, and the month is not over", ago(53, 23), null],
    ["once a month, and the next one is late", ago(61, 31), ago(31)[0]],
    ["one record says nothing about how often", ago(50), null],
    ["nothing at all", [], null],
  ])("%s", (_, days, expected) => {
    expect(stoppedOn(days, YESTERDAY)).toBe(expected);
  });

  test("one hole in a daily record does not make it a weekly one", () => {
    const days = ago(...[30, 29, 28, 27, 20, 19, 18, 17, 16, 15, 14, 13, 12]);
    expect(stoppedOn(days, YESTERDAY)).toBe(ago(12)[0]);
  });
});

describe("in words", () => {
  const words = (
    missing: Parameters<typeof incompleteWords>[0]["missing"],
    unevenRent: { now: number; before: number } | null = null,
  ) => incompleteWords({ missing, unevenRent });

  test("nothing missing, nothing said", () => {
    expect(words([])).toBeNull();
  });

  test("things that stopped on the same day are named together", () => {
    expect(
      words([
        { what: "sales", lastDay: "2026-12-31" },
        { what: "wages", lastDay: "2026-12-31" },
        { what: "rent", lastDay: "2026-12-01" },
      ]),
    ).toBe(
      "These 30 days are not complete: nothing is recorded for sales and wages after Dec 31 and rent after Dec 1.",
    );
  });

  test("rent that fell twice in one of the periods", () => {
    expect(words([], { now: 2, before: 1 })).toBe(
      "Rent is recorded 2 times in these 30 days and once in the 30 before.",
    );
  });
});
