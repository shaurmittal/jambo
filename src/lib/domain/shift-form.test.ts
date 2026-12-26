import { describe, expect, test } from "vitest";
import type {
  OpeningHours,
  PlannedShift,
  ScheduleShift,
} from "./schedule-types";
import { checkShift } from "./shift-checks";
import {
  breakMinutesAllowed,
  defaultShiftTimes,
  formFromShift,
  isQuarterHour,
  moveShift,
  quarterHourTimes,
  shiftFromForm,
  type ShiftFormValues,
} from "./shift-form";
import { shiftMinutes } from "./shifts";

const NEW_YORK = "America/New_York";
// Half an hour off UTC's whole hours: 3 hours 30 minutes behind in winter.
const ST_JOHNS = "America/St_Johns";
const SATURDAY = "2026-12-26";
const SUNDAY = "2026-12-27";
// In New York the clocks jump from 2 AM to 3 AM, and go from 2 AM back to 1 AM.
const SPRING_FORWARD = "2027-03-14";
const FALL_BACK = "2027-11-07";

function form(
  day: string,
  start: string,
  end: string,
  { employeeId = "sam" as string | null, breakMinutes = 30 } = {},
): ShiftFormValues {
  return { employeeId, day, start, end, breakMinutes };
}

describe("shiftFromForm", () => {
  test("turns the store's clock times into instants", () => {
    // New York is 5 hours behind UTC in winter.
    expect(
      shiftFromForm("s1", form(SATURDAY, "10:00", "18:00"), NEW_YORK),
    ).toEqual({
      id: "s1",
      employeeId: "sam",
      startsAt: new Date("2026-12-26T15:00:00Z"),
      endsAt: new Date("2026-12-26T23:00:00Z"),
      breakMinutes: 30,
    });
  });

  test("works in a zone half an hour off UTC", () => {
    const shift = shiftFromForm(
      "s1",
      form(SATURDAY, "10:00", "18:00"),
      ST_JOHNS,
    );
    expect(shift.startsAt).toEqual(new Date("2026-12-26T13:30:00Z"));
    expect(shift.endsAt).toEqual(new Date("2026-12-26T21:30:00Z"));
  });

  test("keeps an open shift open", () => {
    const values = form(SATURDAY, "10:00", "18:00", { employeeId: null });
    expect(shiftFromForm("s1", values, NEW_YORK).employeeId).toBeNull();
  });

  test("an end before the start on the clock is on the next day", () => {
    const shift = shiftFromForm(
      "s1",
      form(SATURDAY, "20:00", "02:00"),
      NEW_YORK,
    );
    expect(shift.endsAt).toEqual(new Date("2026-12-27T07:00:00Z"));
    expect(shiftMinutes(shift)).toBe(6 * 60);
  });

  test("the next day can be in the next year", () => {
    const shift = shiftFromForm(
      "s1",
      form("2026-12-31", "20:00", "02:00"),
      NEW_YORK,
    );
    expect(shift.endsAt).toEqual(new Date("2027-01-01T07:00:00Z"));
  });

  test("midnight can be written 00:00 or 24:00", () => {
    const midnight = new Date("2026-12-27T05:00:00Z");
    for (const end of ["00:00", "24:00"]) {
      const shift = shiftFromForm("s1", form(SATURDAY, "16:00", end), NEW_YORK);
      expect(shift.endsAt).toEqual(midnight);
    }
  });

  test("equal times are a whole day, which the shift check refuses", () => {
    const shift = shiftFromForm(
      "s1",
      form(SATURDAY, "10:00", "10:00"),
      NEW_YORK,
    );
    expect(shiftMinutes(shift)).toBe(24 * 60);
    const { errors } = checkShift(shift, {
      settings: {
        timeZone: NEW_YORK,
        weekStartsOn: 1,
        overtimeWeeklyHours: 40,
        minRestHours: 10,
      },
      openingHours: [],
      employee: null,
      employeeShifts: [],
      availability: [],
      timeOff: [],
    });
    expect(errors).toEqual(["invalid_range"]);
  });

  test("10 AM to 6 PM is 8 hours on the days the clocks change", () => {
    const spring = shiftFromForm(
      "s1",
      form(SPRING_FORWARD, "10:00", "18:00"),
      NEW_YORK,
    );
    expect(spring.startsAt).toEqual(new Date("2027-03-14T14:00:00Z"));
    expect(shiftMinutes(spring)).toBe(8 * 60);

    const fall = shiftFromForm(
      "s1",
      form(FALL_BACK, "10:00", "18:00"),
      NEW_YORK,
    );
    expect(fall.startsAt).toEqual(new Date("2027-11-07T15:00:00Z"));
    expect(shiftMinutes(fall)).toBe(8 * 60);
  });

  test("a night shift over a clock change is an hour shorter or longer", () => {
    const into = (day: string) =>
      shiftMinutes(shiftFromForm("s1", form(day, "20:00", "04:00"), NEW_YORK));
    expect(into("2027-03-13")).toBe(7 * 60);
    expect(into("2027-11-06")).toBe(9 * 60);
  });
});

describe("formFromShift", () => {
  const shiftAt = (startsAt: Date, endsAt: Date): ScheduleShift => ({
    id: "s1",
    employeeId: "sam",
    startsAt,
    endsAt,
    breakMinutes: 15,
  });

  test("gives the store's clock times", () => {
    const shift = shiftAt(
      new Date("2026-12-26T15:00:00Z"),
      new Date("2026-12-26T23:00:00Z"),
    );
    expect(formFromShift(shift, NEW_YORK)).toEqual({
      employeeId: "sam",
      day: SATURDAY,
      start: "10:00",
      end: "18:00",
      breakMinutes: 15,
      endsNextDay: false,
    });
    expect(formFromShift(shift, ST_JOHNS)).toMatchObject({
      start: "11:30",
      end: "19:30",
    });
  });

  test("a shift ending exactly at midnight ends at 00:00 the next day", () => {
    const shift = shiftAt(
      new Date("2026-12-26T21:00:00Z"),
      new Date("2026-12-27T05:00:00Z"),
    );
    expect(formFromShift(shift, NEW_YORK)).toMatchObject({
      day: SATURDAY,
      start: "16:00",
      end: "00:00",
      endsNextDay: true,
    });
  });

  test.each([
    ["a plain day", form(SATURDAY, "10:00", "18:00"), false],
    ["over midnight", form(SATURDAY, "20:00", "02:15"), true],
    ["up to midnight", form(SATURDAY, "16:00", "00:00"), true],
    [
      "an open shift",
      form(SUNDAY, "11:00", "18:00", { employeeId: null }),
      false,
    ],
    ["the clocks go forward", form(SPRING_FORWARD, "10:00", "18:00"), false],
    ["the clocks go back", form(FALL_BACK, "10:00", "18:00"), false],
    ["the night they go forward", form("2027-03-13", "20:00", "04:00"), true],
    ["the night they go back", form("2027-11-06", "20:00", "04:00"), true],
  ])("there and back: %s", (_name, values, endsNextDay) => {
    for (const timeZone of [NEW_YORK, ST_JOHNS]) {
      expect(
        formFromShift(shiftFromForm("s1", values, timeZone), timeZone),
      ).toEqual({ ...values, endsNextDay });
    }
  });
});

describe("defaultShiftTimes", () => {
  // As the database writes them, with seconds.
  const openingHours: OpeningHours[] = [
    { weekday: 0, opensAt: "11:00:00", closesAt: "18:00:00", isClosed: false },
    { weekday: 1, opensAt: null, closesAt: null, isClosed: true },
    { weekday: 6, opensAt: "10:00:00", closesAt: "20:00:00", isClosed: false },
  ];

  test("opening time and 8 hours later", () => {
    expect(defaultShiftTimes(SATURDAY, openingHours)).toEqual({
      start: "10:00",
      end: "18:00",
    });
  });

  test("stops at closing time", () => {
    expect(defaultShiftTimes(SUNDAY, openingHours)).toEqual({
      start: "11:00",
      end: "18:00",
    });
  });

  test("a closed day, or a day without hours, gives 9 to 5", () => {
    const nineToFive = { start: "09:00", end: "17:00" };
    expect(defaultShiftTimes("2026-12-28", openingHours)).toEqual(nineToFive);
    expect(defaultShiftTimes("2026-12-29", openingHours)).toEqual(nineToFive);
  });

  test("a store open until midnight gives times the dropdown has", () => {
    const late: OpeningHours[] = [
      { weekday: 6, opensAt: "18:00", closesAt: "24:00", isClosed: false },
    ];
    const times = defaultShiftTimes(SATURDAY, late);
    expect(times).toEqual({ start: "18:00", end: "00:00" });
    expect(quarterHourTimes()).toContain(times.end);
  });
});

describe("moveShift", () => {
  const at = (day: string, start: string, end: string) =>
    shiftFromForm("s1", form(day, start, end), NEW_YORK);

  test("another day, the same clock times", () => {
    expect(
      moveShift(
        at(SATURDAY, "10:00", "18:00"),
        { day: "2026-12-22", employeeId: "sam" },
        NEW_YORK,
      ),
    ).toEqual(at("2026-12-22", "10:00", "18:00"));
  });

  test("another person, or nobody", () => {
    const shift = at(SATURDAY, "10:00", "18:00");
    for (const employeeId of ["lena", null]) {
      expect(moveShift(shift, { day: SATURDAY, employeeId }, NEW_YORK)).toEqual(
        { ...shift, employeeId },
      );
    }
  });

  test("the same day and person gives an equal shift", () => {
    const shift = at(SATURDAY, "20:00", "02:00");
    const target = { day: SATURDAY, employeeId: "sam" };
    expect(moveShift(shift, target, NEW_YORK)).toEqual(shift);
  });

  test("the same day keeps a start in the hour that happens twice", () => {
    // 06:30 UTC is the second 1:30 AM of that night. Going through the clock
    // time would turn it into the first one, an hour earlier.
    const shift: ScheduleShift = {
      id: "s1",
      employeeId: "sam",
      startsAt: new Date("2027-11-07T06:30:00Z"),
      endsAt: new Date("2027-11-07T12:00:00Z"),
      breakMinutes: 0,
    };
    expect(
      moveShift(shift, { day: FALL_BACK, employeeId: "lena" }, NEW_YORK),
    ).toEqual({ ...shift, employeeId: "lena" });
  });

  test("keeps every other field and does not change the original", () => {
    const planned: PlannedShift = {
      ...at(SATURDAY, "10:00", "18:00"),
      note: "Covering for Lena",
      status: "published",
      source: "manual",
      publishedAt: new Date("2026-12-18T22:00:00Z"),
    };
    const before = structuredClone(planned);
    const moved = moveShift(
      planned,
      { day: SUNDAY, employeeId: null },
      NEW_YORK,
    );
    expect(moved).toEqual({
      ...planned,
      ...at(SUNDAY, "10:00", "18:00"),
      employeeId: null,
    });
    expect(planned).toEqual(before);
  });

  test.each([
    // The day before is 5 hours behind UTC, and that Sunday is 4.
    ["2027-03-13", SPRING_FORWARD, "2027-03-14T14:00:00Z"],
    // The day before is 4 hours behind UTC, and that Sunday is 5.
    ["2027-11-06", FALL_BACK, "2027-11-07T15:00:00Z"],
  ])("10 to 6 from %s to %s still reads 10 to 6", (from, day, startsAt) => {
    const moved = moveShift(
      at(from, "10:00", "18:00"),
      { day, employeeId: "sam" },
      NEW_YORK,
    );
    expect(moved.startsAt).toEqual(new Date(startsAt));
    expect(shiftMinutes(moved)).toBe(8 * 60);
    expect(formFromShift(moved, NEW_YORK)).toMatchObject({
      day,
      start: "10:00",
      end: "18:00",
    });
  });

  test("a shift over midnight still ends the day after it starts", () => {
    const target = { day: "2027-03-13", employeeId: "sam" };
    const moved = moveShift(at(SATURDAY, "20:00", "04:00"), target, NEW_YORK);
    expect(moved).toEqual(at("2027-03-13", "20:00", "04:00"));
    // That night the clocks jump forward, so an hour of it never happens.
    expect(shiftMinutes(moved)).toBe(7 * 60);
  });

  test("works in a zone half an hour off UTC", () => {
    const values = form(SATURDAY, "10:15", "18:45");
    expect(
      moveShift(
        shiftFromForm("s1", values, ST_JOHNS),
        { day: SPRING_FORWARD, employeeId: "sam" },
        ST_JOHNS,
      ),
    ).toEqual(
      shiftFromForm("s1", { ...values, day: SPRING_FORWARD }, ST_JOHNS),
    );
  });
});

describe("quarter hours", () => {
  test("lists the 96 quarter hours of a day in order", () => {
    const times = quarterHourTimes();
    expect(times).toHaveLength(96);
    expect(times.slice(0, 5)).toEqual([
      "00:00",
      "00:15",
      "00:30",
      "00:45",
      "01:00",
    ]);
    expect(times.at(-1)).toBe("23:45");
    expect(new Set(times).size).toBe(96);
    expect(times.toSorted()).toEqual(times);
  });

  test("every listed time is a quarter hour", () => {
    expect(quarterHourTimes().filter((time) => !isQuarterHour(time))).toEqual(
      [],
    );
  });

  test.each([
    "10:10",
    "10:15:00",
    "9:15",
    "24:00",
    "25:00",
    "10:60",
    "noon",
    "",
  ])("%j is not one", (time) => {
    expect(isQuarterHour(time)).toBe(false);
  });
});

test.each([
  [0, true],
  [15, true],
  [30, true],
  [240, true],
  [255, false],
  [20, false],
  [7.5, false],
  [-15, false],
  [Number.NaN, false],
  [Number.POSITIVE_INFINITY, false],
])("a break of %d minutes is allowed: %s", (minutes, allowed) => {
  expect(breakMinutesAllowed(minutes)).toBe(allowed);
});
