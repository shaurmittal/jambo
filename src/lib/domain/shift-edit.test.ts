import { describe, expect, test } from "vitest";
import type { PlannedShift } from "./schedule-types";
import {
  checkShiftInWeek,
  editShift,
  isInSameWeek,
  newShift,
  type ShiftDetails,
} from "./shift-edit";
import { formFromShift } from "./shift-form";
import { shiftMinutes } from "./shifts";
import { demoWeekInput, draftShift, TIME_ZONE } from "./test-support/demo-week";

const SATURDAY = "2026-12-26";
const FALL_BACK = "2027-11-07";
const POSTED_AT = new Date("2026-12-18T22:00:00Z");

const details = (changes: Partial<ShiftDetails> = {}): ShiftDetails => ({
  employeeId: "sam",
  day: SATURDAY,
  start: "12:00",
  end: "16:00",
  breakMinutes: 0,
  note: "",
  ...changes,
});

/** 12 to 4 PM on the demo Saturday, given to the team. */
const posted: PlannedShift = {
  id: "saved",
  employeeId: "sam",
  startsAt: new Date("2026-12-26T17:00:00Z"),
  endsAt: new Date("2026-12-26T21:00:00Z"),
  breakMinutes: 0,
  note: null,
  status: "published",
  source: "copied",
  publishedAt: POSTED_AT,
};

/** What the dialog holds when it opens on a saved shift. */
const opened = (shift: PlannedShift): ShiftDetails => {
  const { employeeId, day, start, end, breakMinutes } = formFromShift(
    shift,
    TIME_ZONE,
  );
  return { employeeId, day, start, end, breakMinutes, note: shift.note ?? "" };
};

describe("newShift", () => {
  test("is a draft that a person typed in and nobody has seen", () => {
    expect(newShift("new", details({ note: "  Keys  " }), TIME_ZONE)).toEqual({
      id: "new",
      employeeId: "sam",
      startsAt: new Date("2026-12-26T17:00:00Z"),
      endsAt: new Date("2026-12-26T21:00:00Z"),
      breakMinutes: 0,
      note: "Keys",
      status: "draft",
      source: "manual",
      publishedAt: null,
    });
  });

  test("a note of only spaces is no note", () => {
    expect(
      newShift("new", details({ note: "   " }), TIME_ZONE).note,
    ).toBeNull();
  });
});

describe("editShift", () => {
  test("a posted shift becomes a draft and keeps when it was posted", () => {
    expect(editShift(posted, details({ end: "17:00" }), TIME_ZONE)).toEqual({
      ...posted,
      endsAt: new Date("2026-12-26T22:00:00Z"),
      status: "draft",
    });
  });

  test.each<[string, Partial<ShiftDetails>]>([
    ["person", { employeeId: "priya" }],
    ["person, to nobody", { employeeId: null }],
    ["day", { day: "2026-12-25" }],
    ["start", { start: "11:00" }],
    ["break", { breakMinutes: 15 }],
    ["note", { note: "Bring the keys" }],
  ])("a change of %s is a change", (_name, change) => {
    const edited = editShift(posted, details(change), TIME_ZONE);
    expect(edited).not.toBe(posted);
    expect(edited.status).toBe("draft");
    expect(edited.publishedAt).toBe(POSTED_AT);
    expect(edited.source).toBe("copied");
  });

  test("saving with nothing changed gives the very same shift", () => {
    const withNote = { ...posted, note: "Bring the keys" };
    for (const saved of [posted, withNote]) {
      expect(editShift(saved, opened(saved), TIME_ZONE)).toBe(saved);
    }
    const spaces = { ...opened(withNote), note: " Bring the keys " };
    expect(editShift(withNote, spaces, TIME_ZONE)).toBe(withNote);
  });

  test("a shift that was never posted stays a draft that was never posted", () => {
    const draft = draftShift("d", "sam", SATURDAY, "12:00", "16:00");
    const edited = editShift(
      draft,
      { ...opened(draft), end: "17:00" },
      TIME_ZONE,
    );
    expect(edited).toMatchObject({ status: "draft", publishedAt: null });
  });

  describe("on the night 1:30 AM happens twice", () => {
    // The second 1:30 AM, after the clocks went back, to 7 AM.
    const late: PlannedShift = {
      ...posted,
      startsAt: new Date("2027-11-07T06:30:00Z"),
      endsAt: new Date("2027-11-07T12:00:00Z"),
    };

    test("a change of anything but the times leaves the times alone", () => {
      expect(opened(late)).toMatchObject({ day: FALL_BACK, start: "01:30" });
      const edited = editShift(
        late,
        { ...opened(late), note: "Stocktake" },
        TIME_ZONE,
      );
      expect(edited.startsAt).toEqual(late.startsAt);
      expect(edited.endsAt).toEqual(late.endsAt);
    });

    test("a change of the end leaves the start alone", () => {
      const edited = editShift(
        late,
        { ...opened(late), end: "08:00" },
        TIME_ZONE,
      );
      expect(edited.startsAt).toEqual(late.startsAt);
      expect(shiftMinutes(edited)).toBe(6.5 * 60);
    });
  });
});

describe("isInSameWeek", () => {
  const settings = { timeZone: TIME_ZONE, weekStartsOn: 1 };
  const on = (day: string, from = "12:00", to = "16:00") =>
    draftShift("s", "sam", day, from, to);

  test("Monday to Sunday is one week when weeks start on Monday", () => {
    expect(isInSameWeek(on("2026-12-21"), on("2026-12-27"), settings)).toBe(
      true,
    );
    expect(isInSameWeek(on("2026-12-27"), on("2026-12-28"), settings)).toBe(
      false,
    );
  });

  test("follows the store's own first day", () => {
    expect(
      isInSameWeek(on("2026-12-27"), on("2026-12-28"), {
        ...settings,
        weekStartsOn: 0,
      }),
    ).toBe(true);
  });

  test("goes by the store's clock, not by UTC", () => {
    // 9 PM on Sunday in New York is already Monday in UTC.
    expect(
      isInSameWeek(
        on("2026-12-27"),
        on("2026-12-27", "21:00", "23:00"),
        settings,
      ),
    ).toBe(true);
  });
});

describe("checkShiftInWeek", () => {
  const input = demoWeekInput(SATURDAY);
  const lena = (from: string, to: string, day = SATURDAY) =>
    draftShift("typed", "lena", day, from, to);

  test("picks out the rows of the shift's own person", () => {
    expect(checkShiftInWeek(lena("12:00", "16:00"), input)).toEqual({
      errors: [],
      warnings: ["outside_availability", "over_max_hours"],
    });
    const nextWeek = demoWeekInput(SATURDAY, "empty");
    expect(
      checkShiftInWeek(lena("12:00", "16:00", "2026-12-31"), nextWeek).errors,
    ).toEqual(["time_off"]);
  });

  test("an open shift can sit next to anybody's", () => {
    const open = draftShift("typed", null, SATURDAY, "12:00", "16:00");
    expect(checkShiftInWeek(open, input)).toEqual({ errors: [], warnings: [] });
  });

  test("does not compare a shift with its own saved version", () => {
    const [saved] = input.shifts.filter(({ employeeId }) => employeeId);
    expect(checkShiftInWeek({ ...saved }, input).errors).toEqual([]);
    expect(checkShiftInWeek({ ...saved, id: "copy" }, input).errors).toEqual([
      "overlap",
    ]);
  });

  test("throws for a person who is not in the data", () => {
    const stranger = { ...lena("12:00", "16:00"), employeeId: "stranger" };
    expect(() => checkShiftInWeek(stranger, input)).toThrow(/unknown employee/);
  });
});
