import { describe, expect, test } from "vitest";
import {
  availabilityForm,
  availabilityRows,
  isWindowEnd,
  isWindowStart,
  openAvailability,
  usualWindow,
  type AvailabilityForm,
  type DayAvailability,
} from "./availability-form";
import type { AvailabilityWindow } from "./schedule-types";

const saved = (weekday: number, from: string, to: string) => ({
  employeeId: "sam",
  weekday,
  from,
  to,
});

/** Every day off, except the days given. */
function week(days: Record<number, DayAvailability>): AvailabilityForm {
  return availabilityForm([], []).map((day, weekday) => days[weekday] ?? day);
}

describe("availabilityForm", () => {
  test("no window means unavailable, and midnight to midnight is all day", () => {
    const form = availabilityForm([saved(6, "00:00:00", "24:00:00")], []);
    expect(form.map(({ kind }) => kind)).toEqual([
      "off",
      "off",
      "off",
      "off",
      "off",
      "off",
      "all_day",
    ]);
  });

  test("hours lose the seconds the database writes", () => {
    const form = availabilityForm([saved(1, "16:00:00", "24:00:00")], []);
    expect(form[1]).toEqual({
      kind: "hours",
      windows: [{ from: "16:00", to: "24:00" }],
    });
  });

  test("every window of a day is there, in order", () => {
    const form = availabilityForm(
      [saved(1, "18:00:00", "22:00:00"), saved(1, "10:00:00", "14:00:00")],
      [],
    );
    expect(form[1]).toEqual({
      kind: "hours",
      windows: [
        { from: "10:00", to: "14:00" },
        { from: "18:00", to: "22:00" },
      ],
    });
  });

  test("a day without hours has the opening hours ready", () => {
    const opening = {
      weekday: 6,
      opensAt: "10:00:00",
      closesAt: "20:00:00",
      isClosed: false,
    };
    expect(availabilityForm([], [opening])[6]).toEqual({
      kind: "off",
      windows: [{ from: "10:00", to: "20:00" }],
    });
  });
});

describe("usualWindow", () => {
  const opening = {
    weekday: 1,
    opensAt: "10:00:00",
    closesAt: "24:00:00",
    isClosed: false,
  };

  test("is the opening hours", () => {
    expect(usualWindow(1, [opening])).toEqual({ from: "10:00", to: "24:00" });
  });

  test.each([
    ["closed", { ...opening, isClosed: true }],
    ["open without times", { ...opening, opensAt: null, closesAt: null }],
    ["open at a time the lists do not have", { ...opening, opensAt: "09:50" }],
  ])("is 9 to 5 on a day the store is %s", (_name, hours) => {
    expect(usualWindow(1, [hours])).toEqual({ from: "09:00", to: "17:00" });
  });
});

describe("availabilityRows", () => {
  test("each choice becomes the rows the database takes", () => {
    const rows = availabilityRows(
      week({
        1: {
          kind: "hours",
          windows: [
            { from: "10:00", to: "14:00" },
            { from: "18:00", to: "24:00" },
          ],
        },
        // The hours behind "off" and "all day" are remembered, not saved.
        2: { kind: "off", windows: [{ from: "09:00", to: "17:00" }] },
        6: { kind: "all_day", windows: [{ from: "09:00", to: "17:00" }] },
      }),
    );
    expect(rows).toEqual([
      { weekday: 1, from: "10:00", to: "14:00" },
      { weekday: 1, from: "18:00", to: "24:00" },
      { weekday: 6, from: "00:00", to: "24:00" },
    ]);
  });

  test("a person who is never available has no rows", () => {
    expect(availabilityRows(week({}))).toEqual([]);
  });

  test("saving what was loaded changes nothing", () => {
    const windows: AvailabilityWindow[] = [
      saved(0, "00:00", "24:00"),
      saved(1, "10:00", "14:00"),
      saved(1, "18:00", "24:00"),
      saved(4, "16:00", "20:15"),
    ];
    expect(availabilityRows(availabilityForm(windows, []))).toEqual(
      windows.map(({ weekday, from, to }) => ({ weekday, from, to })),
    );
  });
});

test("a new person starts out available all week", () => {
  expect(availabilityRows(openAvailability([]))).toEqual(
    [0, 1, 2, 3, 4, 5, 6].map((weekday) => ({
      weekday,
      from: "00:00",
      to: "24:00",
    })),
  );
});

test("a day starts at 00:00 and ends at 24:00, never the other way round", () => {
  expect(isWindowStart("00:00")).toBe(true);
  expect(isWindowEnd("00:00")).toBe(false);
  expect(isWindowStart("24:00")).toBe(false);
  expect(isWindowEnd("24:00")).toBe(true);
  for (const isTime of [isWindowStart, isWindowEnd]) {
    expect(isTime("10:15")).toBe(true);
    expect(isTime("10:10")).toBe(false);
    expect(isTime("")).toBe(false);
  }
});
