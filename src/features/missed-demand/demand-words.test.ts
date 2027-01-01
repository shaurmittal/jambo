import { expect, test } from "vitest";
import { demandTotals, type DemandRequest } from "@/lib/domain/missed-demand";
import {
  dayWords,
  outcomeWords,
  countedWords,
  todayWords,
  valueWords,
} from "./demand-words";

const asked = (
  valueCents: number | null,
  outcome: DemandRequest["outcome"] = "left",
): DemandRequest => ({
  id: "one",
  day: "2027-01-01",
  requestedAt: "2027-01-01T17:00:00Z",
  styleId: null,
  styleName: "On Cloud 6",
  size: "9",
  outcome,
  boughtInstead: null,
  valueCents,
  loggedBy: "Priya",
});

test("says how often a size was asked for only when it was more than once", () => {
  expect(
    countedWords([
      { name: "9", count: 3 },
      { name: "10", count: 1 },
    ]),
  ).toBe("9 ×3, 10");
});

test("names only what happened", () => {
  expect(
    outcomeWords(demandTotals([asked(1), asked(1), asked(1, "will_wait")])),
  ).toBe("2 left without buying, 1 will wait");
});

test("an amount nobody knows is never shown as $0", () => {
  const words = (...values: (number | null)[]) =>
    valueWords(demandTotals(values.map((value) => asked(value))), "USD");
  expect(words(150_00)).toBe("$150");
  expect(words(150_00, null)).toBe("$150 and 1 without a price");
  expect(words(null, null)).toBe("No price known");
});

test("says what came in today", () => {
  expect(todayWords(demandTotals([]))).toBe("None so far today");
  expect(todayWords(demandTotals([asked(1)]))).toBe("and 1 so far today");
});

test("days read like speech", () => {
  expect(dayWords("2027-01-02", "2027-01-02")).toBe("Today");
  expect(dayWords("2027-01-01", "2027-01-02")).toBe("Yesterday");
  expect(dayWords("2026-12-30", "2027-01-02")).toBe("Wed, Dec 30");
});
