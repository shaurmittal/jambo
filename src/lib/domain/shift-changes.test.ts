import { describe, expect, test } from "vitest";
import { withShiftChange } from "./shift-changes";
import { buildWeekView } from "./schedule-view";
import { demoWeekInput, draftShift } from "./test-support/demo-week";

const SATURDAY = "2026-12-26";
const week = demoWeekInput(SATURDAY);
const added = draftShift("added", "sam", SATURDAY, "12:00", "16:00");
const [postedShift] = week.shifts.filter(
  ({ startsAt }) => startsAt > new Date("2026-12-22T00:00:00Z"),
);
const label = (input: typeof week) => buildWeekView(input).status;

describe("withShiftChange", () => {
  test("adds a shift that is not there yet", () => {
    const after = withShiftChange(week, { kind: "save", shift: added });
    expect(after.shifts).toHaveLength(week.shifts.length + 1);
    expect(after.shifts).toContain(added);
    expect(label(after)).toEqual({
      kind: "posted_with_changes",
      unpostedChanges: 1,
    });
  });

  test("puts an edited shift in the place of the saved one", () => {
    const edited = { ...postedShift, status: "draft" as const };
    const after = withShiftChange(week, { kind: "save", shift: edited });
    expect(after.shifts).toHaveLength(week.shifts.length);
    expect(after.shifts[week.shifts.indexOf(postedShift)]).toBe(edited);
  });

  test("a deleted posted shift counts as an unposted change", () => {
    const change = { kind: "delete", shiftId: postedShift.id } as const;
    const after = withShiftChange(week, change);
    expect(after.shifts).not.toContain(postedShift);
    expect(after.posting?.removedSincePublished).toBe(1);
    // The server's answer can arrive while the change is still being shown.
    // Applied on top of that, it must not count twice.
    expect(withShiftChange(after, change)).toBe(after);
  });

  test("a posted shift that was edited still counts when it is deleted", () => {
    const edited = { ...postedShift, status: "draft" as const };
    const after = withShiftChange(
      withShiftChange(week, { kind: "save", shift: edited }),
      { kind: "delete", shiftId: edited.id },
    );
    expect(label(after)).toEqual({
      kind: "posted_with_changes",
      unpostedChanges: 1,
    });
  });

  test("a shift the team never had leaves without a trace", () => {
    const withAdded = withShiftChange(week, { kind: "save", shift: added });
    const after = withShiftChange(withAdded, {
      kind: "delete",
      shiftId: added.id,
    });
    expect(after.shifts).toEqual(week.shifts);
    expect(after.posting).toBe(week.posting);
  });

  test("a week that was never posted has nothing to count", () => {
    const after = withShiftChange(
      { ...week, posting: null },
      { kind: "delete", shiftId: postedShift.id },
    );
    expect(after.posting).toBeNull();
  });
});
