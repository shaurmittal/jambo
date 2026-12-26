import { describe, expect, test } from "vitest";
import { demoEmployees } from "@/lib/demo/schedule";
import { postBlockMessage, whyNotPost } from "./post-week";
import type { WeekViewInput } from "./schedule-view";
import { demoWeekInput, draftShift } from "./test-support/demo-week";

const SATURDAY = "2026-12-26";
const { priya, lena } = demoEmployees;
const posted = demoWeekInput(SATURDAY);
const empty = demoWeekInput(SATURDAY, "empty");

const add = (
  week: WeekViewInput,
  ...shifts: WeekViewInput["shifts"][number][]
) => ({ ...week, shifts: [...week.shifts, ...shifts] });
const without = (week: WeekViewInput, id: string) => ({
  ...week,
  employees: week.employees.map((person) =>
    person.id === id ? { ...person, isActive: false } : person,
  ),
});

describe("whyNotPost", () => {
  test("a week that was never posted can be, once it has a shift", () => {
    expect(whyNotPost(empty)).toEqual({ kind: "empty" });
    const open = draftShift("open", null, "2026-12-29", "12:00", "16:00");
    expect(whyNotPost(add(empty, open))).toBeNull();
  });

  test("shifts just outside the week do not make it a week with shifts", () => {
    const sunday = draftShift("before", "sam", "2026-12-27", "12:00", "16:00");
    const monday = draftShift("after", "sam", "2027-01-04", "16:00", "20:00");
    expect(whyNotPost(add(empty, sunday, monday))).toEqual({ kind: "empty" });
  });

  test("a posted week can be posted again only after a change", () => {
    expect(whyNotPost(posted)).toEqual({ kind: "unchanged" });
    const added = draftShift("new", "sam", SATURDAY, "12:00", "16:00");
    expect(whyNotPost(add(posted, added))).toBeNull();
  });

  test("a deleted shift is a change, also when it was the last one", () => {
    const posting = { publishedAt: new Date(0), removedSincePublished: 1 };
    expect(whyNotPost({ ...posted, posting })).toBeNull();
    expect(whyNotPost({ ...empty, posting })).toBeNull();
  });

  test("warnings never stop a post", () => {
    // Lena isn't available on Saturdays, and this puts her over her maximum.
    const odd = draftShift("odd", "lena", SATURDAY, "12:00", "16:00");
    expect(whyNotPost(add(posted, odd))).toBeNull();
  });

  test("a shift on a day off does", () => {
    const thursday = draftShift("off", "lena", "2026-12-31", "12:00", "16:00");
    expect(whyNotPost(add(empty, thursday))).toEqual({
      kind: "needs_fixing",
      shiftCount: 1,
    });
  });

  test("so do an overlap (both shifts) and times that cannot be", () => {
    const a = draftShift("a", "sam", "2026-12-29", "12:00", "16:00");
    const b = draftShift("b", "sam", "2026-12-29", "15:00", "18:00");
    const c = draftShift("c", null, "2026-12-29", "12:00", "13:00", 60);
    expect(whyNotPost(add(empty, a, b, c))).toEqual({
      kind: "needs_fixing",
      shiftCount: 3,
    });
  });

  test("a deactivated person counts once for each of their shifts", () => {
    const theirs = posted.shifts.filter(
      ({ employeeId }) => employeeId === priya.id,
    );
    // Fixing comes before "nothing changed": it is what there is to do.
    expect(whyNotPost(without(posted, priya.id))).toEqual({
      kind: "needs_fixing",
      shiftCount: theirs.length,
    });
  });

  test("a broken shift just outside the week is not this week's problem", () => {
    const sunday = draftShift("gone", "lena", "2026-12-27", "12:00", "16:00");
    const open = draftShift("open", null, "2026-12-29", "12:00", "16:00");
    expect(whyNotPost(without(add(empty, sunday, open), lena.id))).toBeNull();
  });
});

describe("postBlockMessage", () => {
  test.each([
    [
      { kind: "empty" },
      "This week has no shifts yet. Add or copy some before you post it.",
    ],
    [{ kind: "unchanged" }, "Nothing has changed since this week was posted."],
    [
      { kind: "needs_fixing", shiftCount: 1 },
      "1 shift needs fixing before this week can be posted. Open Warnings to find it.",
    ],
    [
      { kind: "needs_fixing", shiftCount: 3 },
      "3 shifts need fixing before this week can be posted. Open Warnings to find them.",
    ],
  ] as const)("%o", (block, sentence) => {
    expect(postBlockMessage(block)).toBe(sentence);
  });
});
