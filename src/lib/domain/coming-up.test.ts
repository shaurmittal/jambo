import { describe, expect, test } from "vitest";
import { addDays } from "@/lib/time/calendar-day";
import { zonedTimeToUtc } from "@/lib/time/zoned";
import { comingUp, nextWeekStart, type ComingUpInput } from "./coming-up";

const ZONE = "America/New_York";
const WEDNESDAY = "2026-12-23";
const SATURDAY = "2026-12-26";

const day = (date: string, expected: number, baseline: number) =>
  ["12:00", "13:00"].map((time) => ({
    hourStart: zonedTimeToUtc(date, time, ZONE),
    expectedTransactions: expected / 2,
    expectedSalesCents: 0,
    baselineTransactions: baseline / 2,
  }));

const quiet: ComingUpInput = {
  today: WEDNESDAY,
  timeZone: ZONE,
  weekStartsOn: 1,
  forecastHours: [],
  pendingReorders: [],
  isNextWeekPosted: true,
  agenda: [],
};
const say = (input: Partial<ComingUpInput>) =>
  comingUp({ ...quiet, ...input }).map(({ lead, text }) =>
    `${lead} ${text}`.trim(),
  );

describe("busy days", () => {
  test("the demo's Saturday", () => {
    expect(say({ forecastHours: day(SATURDAY, 98, 71) })).toEqual([
      "Saturday forecast traffic is 38% above normal.",
    ]);
  });

  test("from 20% above normal", () => {
    expect(say({ forecastHours: day(SATURDAY, 119, 100) })).toEqual([]);
    expect(say({ forecastHours: day(SATURDAY, 120, 100) })).toHaveLength(1);
  });

  test("from tomorrow to a week from today, in order", () => {
    const busy = [8, 7, 1, 0].flatMap((ahead) =>
      day(addDays(WEDNESDAY, ahead), 150, 100),
    );
    expect(say({ forecastHours: busy })).toEqual([
      "Thursday forecast traffic is 50% above normal.",
      "Next Wednesday forecast traffic is 50% above normal.",
    ]);
  });

  test("a day with nothing to compare with is left out", () => {
    expect(say({ forecastHours: day(SATURDAY, 98, 0) })).toEqual([]);
  });
});

test("a reorder that waits for a decision says when it would arrive", () => {
  const pendingReorders = [
    { id: "b", supplier: "Hoka", arrivesOn: "2027-01-08" },
    { id: "a", supplier: "Nike", arrivesOn: "2027-01-06" },
  ];
  expect(say({ pendingReorders })).toEqual([
    "Jan 6 the Nike delivery arrives, if you approve today.",
    "Jan 8 the Hoka delivery arrives, if you approve today.",
  ]);
});

describe("next week's schedule", () => {
  test("is the week after the one holding today", () => {
    expect(nextWeekStart(WEDNESDAY, 1)).toBe("2026-12-28");
    expect(nextWeekStart("2026-12-27", 1)).toBe("2026-12-28");
    expect(nextWeekStart("2026-12-27", 0)).toBe("2027-01-03");
  });

  test("is only mentioned when it is known not to be posted", () => {
    const [row, ...others] = comingUp({ ...quiet, isNextWeekPosted: false });
    expect(others).toEqual([]);
    expect(row).toMatchObject({
      lead: "Next week's schedule",
      text: "isn't posted yet.",
      scheduleWeek: "2026-12-28",
    });
    expect(say({ isNextWeekPosted: true })).toEqual([]);
    expect(say({ isNextWeekPosted: null })).toEqual([]);
  });
});

describe("agenda items", () => {
  const item = (
    id: string,
    dueOn: string,
    detail: string | null = "is due.",
  ) => ({
    id,
    title: id,
    detail,
    dueOn,
  });

  test("come last, by due date, without the past", () => {
    expect(
      say({
        isNextWeekPosted: false,
        agenda: [
          item("Later", "2027-02-01"),
          item("Gone", "2026-12-22"),
          item("Today", WEDNESDAY, null),
        ],
      }),
    ).toEqual([
      "Next week's schedule isn't posted yet.",
      "Today",
      "Later is due.",
    ]);
  });

  test("five rows at most, what Jambo worked out first", () => {
    const agenda = ["a", "b", "c", "d", "e", "f"].map((id) =>
      item(id, SATURDAY),
    );
    const rows = comingUp({ ...quiet, isNextWeekPosted: false, agenda });
    expect(rows.map(({ lead }) => lead)).toEqual([
      "Next week's schedule",
      "a",
      "b",
      "c",
      "d",
    ]);
  });
});
