import { describe, expect, test } from "vitest";
import { demoEmployees } from "../demo/schedule";
import { utcToZoned } from "../time/zoned";
import type { PlannedShift } from "./schedule-types";
import { buildWeekView, type WeekViewInput } from "./schedule-view";
import { editShift } from "./shift-edit";
import { formFromShift } from "./shift-form";
import {
  dropShift,
  moveRows,
  shiftCell,
  stepCell,
  type ShiftCell,
} from "./shift-move";
import { shiftMinutes } from "./shifts";
import { demoWeekInput, draftShift, TIME_ZONE } from "./test-support/demo-week";

const SATURDAY = "2026-12-26";
const POSTED_AT = new Date("2026-12-18T22:00:00Z");
const { priya, diego, marcus, sam, lena } = demoEmployees;

/** The posted demo week, December 21 to 27, with these shifts added. */
const thisWeek = (...added: PlannedShift[]): WeekViewInput => {
  const input = demoWeekInput(SATURDAY);
  return { ...input, shifts: [...input.shifts, ...added] };
};
/** The week after it, in which Lena is off on Thursday and Friday. */
const emptyWeek = (...added: PlannedShift[]): WeekViewInput => ({
  ...demoWeekInput(SATURDAY, "empty"),
  shifts: added,
});
const cell = (day: string, who: { id: string } | null): ShiftCell => ({
  day,
  employeeId: who && who.id,
});

describe("dropShift", () => {
  const monday = draftShift("s", "diego", "2026-12-28", "10:00", "18:00", 30);

  test("on its own cell there is nothing to do, even for a posted shift", () => {
    const posted = { ...monday, status: "published", publishedAt: POSTED_AT };
    for (const shift of [monday, posted as PlannedShift]) {
      expect(
        dropShift(shift, cell("2026-12-28", diego), emptyWeek(shift)),
      ).toEqual({ kind: "unchanged" });
    }
    const open = draftShift("o", null, "2026-12-28", "10:00", "18:00");
    expect(dropShift(open, cell("2026-12-28", null), emptyWeek(open))).toEqual({
      kind: "unchanged",
    });
  });

  test("on another day it keeps its times and its person", () => {
    expect(
      dropShift(monday, cell("2026-12-30", diego), emptyWeek(monday)),
    ).toEqual({
      kind: "moved",
      shift: draftShift("s", "diego", "2026-12-30", "10:00", "18:00", 30),
      warnings: [],
    });
  });

  test("on another person it keeps its day", () => {
    expect(
      dropShift(monday, cell("2026-12-28", priya), emptyWeek(monday)),
    ).toEqual({
      kind: "moved",
      shift: { ...monday, employeeId: priya.id },
      warnings: [],
    });
  });

  test("goes to the open shifts and back to a person", () => {
    const opened = dropShift(
      monday,
      cell("2026-12-28", null),
      emptyWeek(monday),
    );
    expect(opened).toEqual({
      kind: "moved",
      shift: { ...monday, employeeId: null },
      warnings: [],
    });
    if (opened.kind !== "moved") return;
    expect(
      dropShift(
        opened.shift,
        cell("2026-12-29", diego),
        emptyWeek(opened.shift),
      ),
    ).toMatchObject({ kind: "moved", shift: { employeeId: diego.id } });
  });

  test("is refused on a day off", () => {
    expect(
      dropShift(monday, cell("2026-12-31", lena), emptyWeek(monday)),
    ).toEqual({ kind: "refused", errors: ["time_off"] });
  });

  test("is refused for somebody who has left", () => {
    const week = emptyWeek(monday);
    const employees = week.employees.map((person) =>
      person.id === sam.id ? { ...person, isActive: false } : person,
    );
    expect(
      dropShift(monday, cell("2026-12-28", sam), { ...week, employees }),
    ).toEqual({ kind: "refused", errors: ["inactive"] });
  });

  test("is refused on top of another shift, with every reason", () => {
    const week = thisWeek();
    const [mondays] = week.shifts.filter(
      ({ employeeId, startsAt }) =>
        employeeId === priya.id &&
        utcToZoned(startsAt, TIME_ZONE).day === "2026-12-21",
    );
    expect(dropShift(mondays, cell("2026-12-22", priya), week)).toEqual({
      kind: "refused",
      errors: ["overlap"],
    });
    const employees = week.employees.map((person) =>
      person.id === marcus.id ? { ...person, isActive: false } : person,
    );
    expect(
      dropShift(mondays, cell("2026-12-21", marcus), { ...week, employees }),
    ).toEqual({ kind: "refused", errors: ["overlap", "inactive"] });
  });

  test("a warning does not stop it, and comes along", () => {
    expect(
      dropShift(monday, cell("2026-12-28", sam), emptyWeek(monday)),
    ).toEqual({
      kind: "moved",
      shift: { ...monday, employeeId: sam.id },
      warnings: ["outside_availability"],
    });
  });

  test("a posted shift becomes a draft that knows when it was posted", () => {
    const posted: PlannedShift = {
      ...monday,
      status: "published",
      source: "copied",
      note: "Bring the keys",
      publishedAt: POSTED_AT,
    };
    expect(
      dropShift(posted, cell("2026-12-29", null), emptyWeek(posted)),
    ).toMatchObject({
      kind: "moved",
      shift: {
        status: "draft",
        source: "copied",
        note: "Bring the keys",
        publishedAt: POSTED_AT,
      },
    });
  });

  describe("around the nights the clocks change", () => {
    const weekOf = (weekStart: string, ...shifts: PlannedShift[]) => ({
      ...emptyWeek(...shifts),
      weekStart,
    });

    test.each([
      // [week, from, to, hours that really pass from 8 PM to 4 AM]
      ["2027-03-08", "2027-03-10", "2027-03-13", 7],
      ["2027-11-01", "2027-11-03", "2027-11-06", 9],
    ])(
      "week of %s: 8 PM to 4 AM stays 8 PM to 4 AM",
      (week, from, to, hours) => {
        const shift = draftShift("s", "diego", from, "20:00", "04:00");
        const answer = dropShift(shift, cell(to, diego), weekOf(week, shift));
        if (answer.kind !== "moved") throw new Error(answer.kind);
        expect(formFromShift(answer.shift, TIME_ZONE)).toMatchObject({
          day: to,
          start: "20:00",
          end: "04:00",
          endsNextDay: true,
        });
        expect(shiftMinutes(answer.shift)).toBe(hours * 60);
      },
    );

    test("another person keeps the second 1:30 AM of the night", () => {
      const late: PlannedShift = {
        ...draftShift("s", "diego", "2027-11-07", "01:30", "07:00"),
        startsAt: new Date("2027-11-07T06:30:00Z"),
      };
      const week = weekOf("2027-11-01", late);
      expect(dropShift(late, cell("2027-11-07", priya), week)).toMatchObject({
        kind: "moved",
        shift: { startsAt: late.startsAt, endsAt: late.endsAt },
      });
    });

    test("shows exactly what the server will make of the same fields", () => {
      // On that Sunday there is no 2:30 AM. It becomes 3:30.
      const shift = draftShift("s", "diego", "2027-03-10", "02:30", "09:00");
      const week = weekOf("2027-03-08", shift);
      const answer = dropShift(shift, cell("2027-03-14", diego), week);
      if (answer.kind !== "moved") throw new Error(answer.kind);
      const sent = { ...formFromShift(answer.shift, TIME_ZONE), note: "" };
      expect(editShift(shift, sent, TIME_ZONE)).toEqual(answer.shift);
    });
  });
});

describe("shiftCell", () => {
  test("goes by the store's day and the person", () => {
    // 9 PM in New York is the next day in UTC.
    const late = draftShift("s", "sam", SATURDAY, "21:00", "23:00");
    expect(shiftCell(late, TIME_ZONE)).toEqual(cell(SATURDAY, sam));
  });
});

describe("stepCell", () => {
  const rows = moveRows(buildWeekView(emptyWeek()));
  const step = (from: ShiftCell, direction: Parameters<typeof stepCell>[1]) =>
    stepCell(from, direction, rows);

  test("the rows are the ones on the page, open shifts first", () => {
    expect(rows.days).toHaveLength(7);
    expect(rows.employeeIds.slice(0, 3)).toEqual([null, priya.id, diego.id]);
  });

  test("goes one day or one row at a time", () => {
    const from = cell("2026-12-29", priya);
    expect(step(from, "left")).toEqual(cell("2026-12-28", priya));
    expect(step(from, "right")).toEqual(cell("2026-12-30", priya));
    expect(step(from, "up")).toEqual(cell("2026-12-29", null));
    expect(step(from, "down")).toEqual(cell("2026-12-29", diego));
  });

  test("stops at the edges", () => {
    const corner = cell("2026-12-28", null);
    expect(step(corner, "left")).toBeNull();
    expect(step(corner, "up")).toBeNull();
    const last = {
      day: "2027-01-03",
      employeeId: rows.employeeIds.at(-1) ?? null,
    };
    expect(step(last, "right")).toBeNull();
    expect(step(last, "down")).toBeNull();
  });

  test("goes nowhere from a cell that is not on the page", () => {
    expect(step(cell("2026-12-29", { id: "gone" }), "right")).toBeNull();
  });
});
