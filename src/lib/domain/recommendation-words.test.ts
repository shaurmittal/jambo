import { describe, expect, test } from "vitest";
import { buildDemoToday } from "@/lib/demo/today";
import {
  parseRecommendationContent,
  type RecommendationContent,
} from "./recommendation-payloads";
import {
  changeWords,
  countOf,
  hoursWords,
  metricsLine,
  weekHoursWords,
} from "./recommendation-words";

const seeded = buildDemoToday(
  "northside",
  "2026-12-23",
  new Date("2026-12-23T15:00:00Z"),
  { storeId: "any", timeZone: "America/New_York" },
).recommendations.map((row) => parseRecommendationContent(row)!);

const shift = (
  changes: Partial<
    Extract<RecommendationContent, { kind: "add_shift" }>["metrics"]
  > = {},
): RecommendationContent => ({
  kind: "add_shift",
  payload: {
    employeeId: "11111111-1111-4111-8111-1111111111e4",
    startsAt: "2026-12-26T17:00:00.000Z",
    endsAt: "2026-12-26T21:00:00.000Z",
    breakMinutes: 0,
  },
  metrics: {
    chip: { text: "Peak traffic · Sat 12–4 PM", tone: "warning" },
    costCents: 7200,
    employeeName: "Sam Carter",
    weekPaidMinutesAfter: 1200,
    maxWeeklyHours: 24,
    ...changes,
  },
  evidence: {
    day: "2026-12-26",
    opensAt: "10:00",
    closesAt: "20:00",
    hours: [],
    gap: { startTime: "12:00", endTime: "16:00" },
    aboveNormalPct: 38,
  },
});

describe("the line under the title", () => {
  test("of the demo's reorder and markdown", () => {
    expect(seeded.map((content) => metricsLine(content, "USD"))).toEqual([
      "12 pairs · $1,080 · arrives Jan 6",
      "31 in stock · up to $2,790 back",
    ]);
  });

  test("of a shift", () => {
    expect(metricsLine(shift(), "USD")).toBe(
      "4 hours · $72 · Sam at 20 of 24 hours",
    );
  });

  test("of a shift without a known cost never says $0", () => {
    expect(metricsLine(shift({ costCents: null }), "USD")).toBe(
      "4 hours · Sam at 20 of 24 hours",
    );
  });

  test("of an open shift", () => {
    const open = shift({
      employeeName: null,
      weekPaidMinutesAfter: null,
      maxWeeklyHours: null,
    });
    expect(metricsLine(open, "USD")).toBe(
      "4 hours · $72 · open shift, nobody assigned",
    );
  });
});

test("one and many", () => {
  expect(countOf(1, "pair")).toBe("1 pair");
  expect(countOf(0, "pair")).toBe("0 pairs");
  expect(hoursWords(60)).toBe("1 hour");
  expect(hoursWords(210)).toBe("3.5 hours");
  expect(weekHoursWords("Sam Carter", null, null)).toBe("Sam");
});

describe("what the owner changed", () => {
  const [reorder, markdown] = seeded;

  test("in a markdown", () => {
    if (markdown.kind !== "markdown") throw new Error("Not the markdown");
    expect(changeWords(markdown, { ...markdown.payload, percentOff: 15 })).toBe(
      "You changed it to 15% off.",
    );
  });

  test("in a reorder, without the sizes that are not ordered", () => {
    if (reorder.kind !== "reorder") throw new Error("Not the reorder");
    const sizes = [
      { size: "8.5", quantity: 0 },
      { size: "9", quantity: 4 },
      { size: "10", quantity: 1 },
    ];
    expect(changeWords(reorder, { ...reorder.payload, sizes })).toBe(
      "You changed it to 5 pairs: 4 of size 9 and 1 of size 10.",
    );
  });

  test("in a shift is said by the answer itself", () => {
    const content = shift();
    expect(changeWords(content, content.payload)).toBeNull();
  });
});
