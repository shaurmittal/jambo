import { describe, expect, test } from "vitest";
import { demoEmployees } from "@/lib/demo/schedule";
import { printableWeek, printStatus } from "./print-week";
import { buildWeekView, type WeekViewInput } from "./schedule-view";
import { demoWeekInput, draftShift } from "./test-support/demo-week";

const SATURDAY = "2026-12-26";
const SUNDAY = "2026-12-27";

const printed = (input: WeekViewInput) => printableWeek(buildWeekView(input));

/** Every field name anywhere inside a value. */
function fieldNames(value: unknown): string[] {
  if (typeof value !== "object" || value === null) return [];
  if (value instanceof Date) return [];
  return Object.entries(value).flatMap(([name, inner]) =>
    Array.isArray(value) ? fieldNames(inner) : [name, ...fieldNames(inner)],
  );
}

describe("printableWeek", () => {
  test("keeps the people, their hours and the hours of each day", () => {
    const view = buildWeekView(demoWeekInput(SATURDAY));
    const week = printableWeek(view);
    expect(week.rows.map(({ name }) => name)).toEqual(
      view.rows.map(({ employee }) => employee.fullName),
    );
    expect(week.rows.map(({ paidMinutes }) => paidMinutes)).toEqual(
      view.rows.map(({ weekPaidMinutes }) => weekPaidMinutes),
    );
    expect(week.days.map(({ paidMinutes }) => paidMinutes)).toEqual(
      view.days.map(({ paidMinutes }) => paidMinutes),
    );
  });

  test("holds only what is printed: no cost, forecast, note or warning", () => {
    const input = demoWeekInput(SATURDAY);
    const withNote = {
      ...draftShift("odd", "lena", SATURDAY, "12:00", "16:00"),
      note: "Ask about the keys",
    };
    const week = printed({ ...input, shifts: [...input.shifts, withNote] });
    expect(new Set(fieldNames(week))).toEqual(
      new Set([
        "days",
        "day",
        "isClosed",
        "paidMinutes",
        "openShifts",
        "rows",
        "id",
        "name",
        "role",
        "cells",
        "isTimeOff",
        "shifts",
        "startsAt",
        "endsAt",
        "isDraft",
        "status",
        "kind",
        "unpostedChanges",
        "hasShifts",
      ]),
    );
  });

  test("puts a person's shifts of one day in the order they start", () => {
    const input = demoWeekInput(SATURDAY, "empty");
    const day = "2026-12-28";
    const week = printed({
      ...input,
      shifts: [
        draftShift("late", "priya", day, "15:00", "19:00"),
        draftShift("early", "priya", day, "10:00", "13:00"),
      ],
    });
    const priya = week.rows.find(({ id }) => id === demoEmployees.priya.id);
    expect(priya?.cells[0].shifts.map(({ id }) => id)).toEqual([
      "early",
      "late",
    ]);
    expect(priya?.cells[0].shifts[0].isDraft).toBe(true);
  });

  test("has a row of open shifts only when there are any", () => {
    const input = demoWeekInput(SATURDAY);
    expect(printed(input).openShifts).toBeNull();

    const open = draftShift("open", null, SUNDAY, "12:00", "16:00");
    const week = printed({ ...input, shifts: [...input.shifts, open] });
    expect(week.openShifts?.map((shifts) => shifts.length)).toEqual([
      0, 0, 0, 0, 0, 0, 1,
    ]);
  });
});

describe("printStatus", () => {
  test("a posted week is final", () => {
    expect(printStatus({ kind: "posted" })).toEqual({
      isFinal: true,
      text: "Posted to the team",
    });
  });

  test("a draft says that it is not final", () => {
    expect(printStatus({ kind: "draft" })).toEqual({
      isFinal: false,
      text: "Draft, not final. This week is not posted to the team yet.",
    });
  });

  test.each([
    [1, "Not final. 1 change is not posted to the team yet."],
    [3, "Not final. 3 changes are not posted to the team yet."],
  ])("a posted week with %i change(s) is not final", (count, text) => {
    expect(
      printStatus({ kind: "posted_with_changes", unpostedChanges: count }),
    ).toEqual({ isFinal: false, text });
  });
});
