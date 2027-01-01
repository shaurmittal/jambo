import { expect, test } from "vitest";
import { coverageReport, type CoverageCheck } from "./coverage-report";

const check = (changes: Partial<CoverageCheck> = {}): CoverageCheck => ({
  added: 0,
  waiting: 0,
  hasGaps: false,
  hasForecast: true,
  shortUntil: null,
  ...changes,
});

test.each([
  [
    { added: 1, waiting: 1, hasGaps: true },
    "Jambo suggests 1 shift. Nothing happens until you approve.",
  ],
  [
    { added: 2, waiting: 3, hasGaps: true },
    "Jambo suggests 2 more shifts. Nothing happens until you approve.",
  ],
  [
    { waiting: 1, hasGaps: true },
    "Nothing new. Jambo's suggestion for this week is still waiting for you.",
  ],
  [
    { waiting: 2, hasGaps: true },
    "Nothing new. Jambo's suggestions for this week are still waiting for you.",
  ],
  [
    { hasGaps: true },
    "Nothing new. The week still has a gap, but you already decided on it or there is an open shift for it.",
  ],
  [
    {},
    "No shift to add. Nothing still to come this week is short for 2 hours or more.",
  ],
  [
    { hasForecast: false },
    "No shift to add. There is no forecast for this week yet, so Jambo only checked the fewest people you want on the floor.",
  ],
  [
    { shortUntil: "4 PM" },
    "You're short of staff right now, until 4 PM. Jambo only suggests shifts that haven't started, so add one yourself if you can.",
  ],
  [
    { shortUntil: "4 PM", added: 1, waiting: 1, hasGaps: true },
    "Jambo suggests 1 shift. Nothing happens until you approve. You're also short of staff right now, until 4 PM.",
  ],
])("%o", (changes, sentence) => {
  expect(coverageReport(check(changes))).toBe(sentence);
});
